#!/usr/bin/env python3
"""
Deterministic verifier for Muse interactive stories, branching mini-pages, and card-deal flows.
Covers:
1. Duplicate card / step numbering detection (e.g. Luna duplicate Card #10).
2. Option label vs transition copy vs score/state tag consistency (e.g. Pip mismatch).
3. Graph reachability: dead-end non-terminal nodes, unreachable nodes, unreferenced endings.
4. Full path enumeration metrics: max/min cumulative cost vs max single-step cost (e.g. Iggy benchmark).
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class AuditReport:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    def fail(self, code: str, detail: str) -> None:
        self.ok = False
        self.errors.append(f"[{code}] {detail}")

    def warn(self, code: str, detail: str) -> None:
        self.warnings.append(f"[{code}] {detail}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings,
            "stats": self.stats,
        }


def _check_choice_alignment(node_id: str, idx: int, choice: dict[str, Any], valid_tags: dict[str, list[str]], report: AuditReport) -> None:
    label = str(choice.get("label") or "").strip()
    transition = str(choice.get("transition") or "").strip()
    score_tag = str(choice.get("score_tag") or "").strip()
    declared_intent = str(choice.get("intent") or "").strip()

    if not label:
        report.fail("EMPTY_OPTION_LABEL", f"Node '{node_id}' option #{idx} has empty label.")
        return

    # Explicit conflict keywords when score_tag / valid_tags mapping is provided
    if score_tag and valid_tags:
        if score_tag not in valid_tags:
            report.fail("UNKNOWN_SCORE_TAG", f"Node '{node_id}' option #{idx} uses undeclared score_tag '{score_tag}'.")
        else:
            keywords = valid_tags[score_tag]
            # Check if transition text contradicts the score_tag keywords while matching a DIFFERENT score_tag's keywords
            if transition and keywords:
                matches_own = any(k in transition for k in keywords)
                conflicting_tags = [
                    other_tag for other_tag, other_kws in valid_tags.items()
                    if other_tag != score_tag and any(okw in transition for okw in other_kws)
                ]
                if not matches_own and conflicting_tags:
                    report.fail(
                        "TAG_COPY_MISMATCH",
                        f"Node '{node_id}' option #{idx} ('{label}') credits score_tag='{score_tag}', "
                        f"but transition copy ('{transition}') matches conflicting tag(s) {conflicting_tags}.",
                    )

    if declared_intent and score_tag and declared_intent != score_tag:
        report.fail(
            "INTENT_TAG_MISMATCH",
            f"Node '{node_id}' option #{idx} ('{label}') has intent='{declared_intent}' != score_tag='{score_tag}'.",
        )


def verify_story_spec(spec: dict[str, Any], max_paths: int = 50000) -> AuditReport:
    report = AuditReport()
    nodes_list = spec.get("nodes")
    if not isinstance(nodes_list, list) or not nodes_list:
        report.fail("INVALID_SPEC", "'nodes' must be a non-empty list.")
        return report

    start_id = str(spec.get("start") or nodes_list[0].get("id") or "")
    valid_tags: dict[str, list[str]] = spec.get("score_tags") or {}

    # 1. Duplicate node IDs or duplicate step/card numbers (Luna #10 bug)
    nodes_by_id: dict[str, dict[str, Any]] = {}
    seen_step_numbers: dict[Any, str] = {}
    for raw in nodes_list:
        nid = str(raw.get("id") or "").strip()
        if not nid:
            report.fail("MISSING_NODE_ID", "Found node without 'id'.")
            continue
        if nid in nodes_by_id:
            report.fail("DUPLICATE_NODE_ID", f"Duplicate node id '{nid}'.")
            continue
        nodes_by_id[nid] = raw

        step_no = raw.get("step_number")
        if step_no is not None:
            if step_no in seen_step_numbers:
                report.fail(
                    "DUPLICATE_STEP_NUMBER",
                    f"Duplicate step/card number '{step_no}' shared by '{seen_step_numbers[step_no]}' and '{nid}'.",
                )
            else:
                seen_step_numbers[step_no] = nid

    if start_id not in nodes_by_id:
        report.fail("MISSING_START_NODE", f"Start node '{start_id}' does not exist.")
        return report

    # 2. Per-node option validation & target existence
    for nid, node in nodes_by_id.items():
        is_ending = bool(node.get("is_ending", False))
        choices = node.get("choices") or []
        if is_ending and choices:
            report.fail("ENDING_HAS_CHOICES", f"Ending node '{nid}' must not define outgoing choices.")
        if not is_ending and not choices:
            report.fail("DEAD_END_NODE", f"Non-ending node '{nid}' has zero outgoing choices.")
        for idx, ch in enumerate(choices, start=1):
            _check_choice_alignment(nid, idx, ch, valid_tags, report)
            nxt = str(ch.get("next") or "").strip()
            if not nxt or nxt not in nodes_by_id:
                report.fail("BROKEN_JUMP_TARGET", f"Node '{nid}' option #{idx} jumps to missing target '{nxt}'.")

    # 3. Full path enumeration (reachability, cycle detection, cumulative vs single-step spend)
    visited_nodes: set[str] = set()
    reached_endings: set[str] = set()
    complete_paths = 0
    cumulative_costs: list[float] = []
    max_single_cost = 0.0
    max_single_detail = ""

    stack: list[tuple[str, list[str], float]] = [(start_id, [start_id], float(nodes_by_id[start_id].get("cost", 0) or 0))]
    while stack:
        curr_id, path, cum_cost = stack.pop()
        visited_nodes.add(curr_id)
        node = nodes_by_id[curr_id]
        node_cost = float(node.get("cost", 0) or 0)
        if node_cost > max_single_cost:
            max_single_cost = node_cost
            max_single_detail = f"node:{curr_id}"

        if node.get("is_ending", False):
            reached_endings.add(curr_id)
            complete_paths += 1
            cumulative_costs.append(cum_cost)
            if complete_paths > max_paths:
                report.warn("PATH_CAP_REACHED", f"Stopped enumeration at {max_paths} paths.")
                break
            continue

        for idx, ch in enumerate(node.get("choices") or [], start=1):
            nxt = str(ch.get("next") or "").strip()
            ch_cost = float(ch.get("cost", 0) or 0)
            if ch_cost > max_single_cost:
                max_single_cost = ch_cost
                max_single_detail = f"{curr_id}#opt{idx}"
            if not nxt or nxt not in nodes_by_id:
                continue
            if nxt in path:
                report.fail("CYCLE_DETECTED", f"Cycle detected along path {' -> '.join(path + [nxt])}.")
                continue
            next_node_cost = float(nodes_by_id[nxt].get("cost", 0) or 0)
            stack.append((nxt, path + [nxt], cum_cost + ch_cost + next_node_cost))

    unreachable = sorted(set(nodes_by_id.keys()) - visited_nodes)
    if unreachable:
        report.fail("UNREACHABLE_NODES", f"Unreachable node(s) from '{start_id}': {unreachable}")

    declared_endings = sorted(nid for nid, n in nodes_by_id.items() if n.get("is_ending", False))
    unreached_endings = sorted(set(declared_endings) - reached_endings)
    if unreached_endings:
        report.fail("UNREACHABLE_ENDINGS", f"Ending(s) never reached: {unreached_endings}")

    # Optional budget assertions (Iggy benchmark)
    if "assert_max_cumulative_cost" in spec and cumulative_costs:
        expected_cum = float(spec["assert_max_cumulative_cost"])
        actual_cum = max(cumulative_costs)
        if abs(actual_cum - expected_cum) > 1e-6:
            report.fail("MAX_CUMULATIVE_COST_MISMATCH", f"Declared max cumulative cost {expected_cum} != enumerated {actual_cum}.")
    if "assert_max_single_cost" in spec:
        expected_single = float(spec["assert_max_single_cost"])
        if abs(max_single_cost - expected_single) > 1e-6:
            report.fail("MAX_SINGLE_COST_MISMATCH", f"Declared max single cost {expected_single} != enumerated {max_single_cost} ({max_single_detail}).")

    report.stats = {
        "total_nodes": len(nodes_by_id),
        "declared_endings": len(declared_endings),
        "reached_endings": len(reached_endings),
        "enumerated_complete_paths": complete_paths,
        "min_cumulative_cost": min(cumulative_costs) if cumulative_costs else 0.0,
        "max_cumulative_cost": max(cumulative_costs) if cumulative_costs else 0.0,
        "max_single_step_cost": max_single_cost,
        "max_single_step_source": max_single_detail,
    }
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify Muse interactive story / mini-page JSON spec.")
    ap.add_argument("spec_file", help="Path to story JSON spec.")
    args = ap.parse_args()
    data = json.loads(Path(args.spec_file).read_text(encoding="utf-8"))
    rep = verify_story_spec(data)
    print(json.dumps(rep.to_dict(), ensure_ascii=False, indent=2))
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main())
