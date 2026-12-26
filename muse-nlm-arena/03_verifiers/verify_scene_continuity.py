#!/usr/bin/env python3
"""
Deterministic verifier for Muse shot/scene continuity & spot-the-difference spec checklists.
Covers:
1. Shot-to-shot continuity (e.g. Lapis《切镜头以后》: declared 1 continuity break per scene,
   catches undeclared prop coordinate/state drift like cup moving x=120 -> x=160).
2. Spot-the-difference full checklist gate (e.g. 082 gate: blocks incomplete item counts,
   missing coordinates/radii, or category quota violations before sign-off).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def verify_continuity_scenes(spec: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    scene_summaries: list[dict[str, Any]] = []
    coord_tol = float(spec.get("coord_tolerance", 0.0))

    scenes = spec.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        return {"ok": False, "errors": ["[INVALID_SPEC] 'scenes' must be a non-empty list."], "scenes": []}

    for sc in scenes:
        sid = str(sc.get("scene_id") or "unknown")
        expected_breaks = int(sc.get("declared_break_count", 1))
        declared_targets = set(sc.get("declared_break_objects") or [])
        shot_a: dict[str, dict[str, Any]] = sc.get("shot_a") or {}
        shot_b: dict[str, dict[str, Any]] = sc.get("shot_b") or {}

        all_objs = sorted(set(shot_a.keys()) | set(shot_b.keys()))
        actual_changes: dict[str, list[str]] = {}

        for obj in all_objs:
            if obj not in shot_a:
                actual_changes[obj] = ["added_in_shot_b"]
                continue
            if obj not in shot_b:
                actual_changes[obj] = ["removed_in_shot_b"]
                continue
            pa, pb = shot_a[obj], shot_b[obj]
            diffs: list[str] = []
            for axis in ("x", "y"):
                if axis in pa or axis in pb:
                    va, vb = float(pa.get(axis, 0)), float(pb.get(axis, 0))
                    if abs(vb - va) > coord_tol:
                        diffs.append(f"{axis}:{va:g}->{vb:g}")
            for prop in sorted((set(pa.keys()) | set(pb.keys())) - {"x", "y"}):
                if pa.get(prop) != pb.get(prop):
                    diffs.append(f"{prop}:{pa.get(prop)}->{pb.get(prop)}")
            if diffs:
                actual_changes[obj] = diffs

        if len(actual_changes) != expected_breaks:
            errors.append(
                f"[BREAK_COUNT_MISMATCH] Scene '{sid}' declared {expected_breaks} break(s), "
                f"but {len(actual_changes)} object(s) actually changed: {actual_changes}"
            )

        if declared_targets:
            undeclared = sorted(set(actual_changes.keys()) - declared_targets)
            missing = sorted(declared_targets - set(actual_changes.keys()))
            if undeclared:
                errors.append(
                    f"[UNDECLARED_PROP_DRIFT] Scene '{sid}' has undeclared drift on {undeclared}: "
                    f"{ {k: actual_changes[k] for k in undeclared} }"
                )
            if missing:
                errors.append(
                    f"[DECLARED_BREAK_UNCHANGED] Scene '{sid}' declared break on {missing}, but properties did not change."
                )

        scene_summaries.append({
            "scene_id": sid,
            "declared_break_count": expected_breaks,
            "actual_break_count": len(actual_changes),
            "changed_objects": actual_changes,
        })

    return {"ok": len(errors) == 0, "error_count": len(errors), "errors": errors, "scenes": scene_summaries}


def verify_spot_diff_checklist(spec: dict[str, Any]) -> dict[str, Any]:
    """
    Blocks premature sign-off when full item coordinates/radii are missing or category quotas fail
    (e.g. 2026-12-13 composition gate: 8 items, >=2 length/size, >=2 shape, add_remove + flip <= 2).
    """
    errors: list[str] = []
    expected_total = int(spec.get("expected_items", 8))
    items = spec.get("items") or []

    if len(items) != expected_total:
        errors.append(f"[INCOMPLETE_CHECKLIST] Expected {expected_total} items with full coordinates, got {len(items)}.")

    cat_counts: dict[str, int] = {}
    for idx, it in enumerate(items, start=1):
        iid = str(it.get("id") or f"d{idx}")
        for req in ("x", "y", "r", "category", "description"):
            if it.get(req) is None or str(it.get(req)).strip() == "":
                errors.append(f"[MISSING_FIELD] Item '{iid}' is missing required field '{req}' (do not sign off partial text).")
        cat = str(it.get("category") or "").strip().lower()
        if cat:
            cat_counts[cat] = cat_counts.get(cat, 0) + 1

    if spec.get("enforce_20261213_quota", True) and len(items) == expected_total:
        len_cnt = cat_counts.get("length", 0)
        shape_cnt = cat_counts.get("shape", 0)
        add_flip = cat_counts.get("add_remove", 0) + cat_counts.get("flip", 0)
        color_cnt = cat_counts.get("color", 0)
        if len_cnt < 2:
            errors.append(f"[QUOTA_LENGTH_LOW] Need >=2 'length' diffs, got {len_cnt}.")
        if shape_cnt < 2:
            errors.append(f"[QUOTA_SHAPE_LOW] Need >=2 'shape' diffs, got {shape_cnt}.")
        if add_flip > 2:
            errors.append(f"[QUOTA_ADD_FLIP_HIGH] 'add_remove' + 'flip' must be <=2, got {add_flip} ({cat_counts}).")
        if color_cnt > 1:
            errors.append(f"[QUOTA_COLOR_HIGH] 'color' must be <=1, got {color_cnt} ({cat_counts}).")

    return {"ok": len(errors) == 0, "error_count": len(errors), "errors": errors, "category_counts": cat_counts}


def verify_review_signoff(record: dict[str, Any]) -> dict[str, Any]:
    """
    ERR-004 gate: blocks review approval when full primary text (coords/radii/details)
    was not verified, or when a prior message flagged missing material without citing
    the supplemental primary message ID.
    """
    errors: list[str] = []
    approved = bool(record.get("approved", False))
    fulltext_verified = bool(record.get("fulltext_verified", False))
    prior_missing = bool(record.get("prior_missing_material_noted", False))
    supplement_id = str(record.get("supplement_source_id") or "").strip()
    verified_fields = record.get("verified_detail_fields") or []

    if approved:
        if not fulltext_verified:
            errors.append("[SIGNOFF_WITHOUT_FULLTEXT] Cannot approve based on summary alone; primary fulltext must be verified.")
        if prior_missing and not supplement_id:
            errors.append("[CONTRADICTORY_SIGNOFF] Prior review noted missing material, but approval cites no supplemental source ID.")
        if not verified_fields:
            errors.append("[EMPTY_VERIFIED_FIELDS] Approval must list concrete primary fields checked (e.g. coordinates, radii).")

    return {"ok": len(errors) == 0, "error_count": len(errors), "errors": errors}


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Muse scene continuity, spot-diff checklist, or review signoff JSON.")
    ap.add_argument("spec_file", help="Path to JSON spec.")
    ap.add_argument("--mode", choices=["continuity", "checklist", "signoff"], default="continuity")
    args = ap.parse_args()
    data = json.loads(Path(args.spec_file).read_text(encoding="utf-8"))
    if args.mode == "continuity":
        res = verify_continuity_scenes(data)
    elif args.mode == "checklist":
        res = verify_spot_diff_checklist(data)
    else:
        res = verify_review_signoff(data)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
