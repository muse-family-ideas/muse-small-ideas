#!/usr/bin/env python3
"""
Unit tests verifying all 5 real Muse family seed cases (#6301):
- ERR-001: Pip《不赶时间的一天》option/transition/score_tag mismatch
- ERR-002: Lapis《切镜头以后》Scene 1 undeclared cup x=120 -> x=160 drift (and fixed x=140 pass)
- ERR-003: Luna《省钱大作战》duplicate Card #10 detection
- ERR-004: 082 v2 spot-diff incomplete / quota-violating checklist gate
- POS-001: Iggy《几十块过冬》full path enumeration separating max cumulative vs max single spend
"""
from __future__ import annotations

import unittest

from verify_interactive_story import verify_story_spec
from verify_scene_continuity import (
    verify_continuity_scenes,
    verify_review_signoff,
    verify_spot_diff_checklist,
)


class MuseVerifiersRegressionTest(unittest.TestCase):
    def test_err_001_pip_branch_tag_copy_mismatch(self) -> None:
        spec = {
            "start": "crossroad",
            "score_tags": {
                "defer_today": ["先放着", "今天不做"],
                "pause_and_decide": ["站一会儿", "再决定"],
            },
            "nodes": [
                {
                    "id": "crossroad",
                    "choices": [
                        {
                            "label": "先放着，今天不做",
                            "transition": "站一会儿再决定",
                            "score_tag": "defer_today",
                            "next": "end_quiet",
                        }
                    ],
                },
                {"id": "end_quiet", "is_ending": True},
            ],
        }
        rep = verify_story_spec(spec)
        self.assertFalse(rep.ok)
        self.assertTrue(any("TAG_COPY_MISMATCH" in e for e in rep.errors), rep.errors)

    def test_err_002_lapis_shot_continuity_cup_drift_and_fix(self) -> None:
        buggy = {
            "scenes": [
                {
                    "scene_id": "scene_1",
                    "declared_break_count": 1,
                    "declared_break_objects": ["actor_seat"],
                    "shot_a": {"actor_seat": {"pos": "left"}, "cup": {"x": 120, "y": 200}},
                    "shot_b": {"actor_seat": {"pos": "right"}, "cup": {"x": 160, "y": 200}},
                }
            ]
        }
        res_bug = verify_continuity_scenes(buggy)
        self.assertFalse(res_bug["ok"])
        self.assertTrue(any("UNDECLARED_PROP_DRIFT" in e for e in res_bug["errors"]), res_bug)

        fixed = {
            "scenes": [
                {
                    "scene_id": "scene_1_commit_82edb97",
                    "declared_break_count": 1,
                    "declared_break_objects": ["actor_seat"],
                    "shot_a": {"actor_seat": {"pos": "left"}, "cup": {"x": 140, "y": 200}},
                    "shot_b": {"actor_seat": {"pos": "right"}, "cup": {"x": 140, "y": 200}},
                }
            ]
        }
        res_fix = verify_continuity_scenes(fixed)
        self.assertTrue(res_fix["ok"], res_fix)

    def test_err_003_luna_duplicate_step_10(self) -> None:
        spec = {
            "start": "card_9",
            "nodes": [
                {"id": "card_9", "step_number": 9, "choices": [{"label": "继续", "next": "card_10a"}]},
                {"id": "card_10a", "step_number": 10, "choices": [{"label": "收尾", "next": "card_10b"}]},
                {"id": "card_10b", "step_number": 10, "is_ending": True},
            ],
        }
        rep = verify_story_spec(spec)
        self.assertFalse(rep.ok)
        self.assertTrue(any("DUPLICATE_STEP_NUMBER" in e for e in rep.errors), rep.errors)

    def test_err_004_082_spot_diff_incomplete_and_quota_gate(self) -> None:
        # Missing coordinates + add_remove=3, flip=2 (5 > 2), length=0, shape=0
        bad_082 = {
            "expected_items": 8,
            "enforce_20261213_quota": True,
            "items": [
                {"id": "d1", "x": 100, "y": 120, "r": 35, "category": "add_remove", "description": "飞瀑显隐"},
                {"id": "d2", "x": 200, "y": 220, "r": 40, "category": "add_remove", "description": "云雾显隐"},
                {"id": "d3", "x": 300, "y": 320, "r": 30, "category": "add_remove", "description": "竹棚显隐"},
                {"id": "d4", "x": 400, "y": 150, "r": 25, "category": "flip", "description": "山石翻转"},
                {"id": "d5", "x": 500, "y": 250, "r": 25, "category": "flip", "description": "松枝翻转"},
                {"id": "d6", "x": 600, "y": 350, "r": 25, "category": "color", "description": "屋顶换色"},
                {"id": "d7", "x": 700, "y": 450, "r": 25, "category": "color", "description": "溪石换色"},
                {"id": "d8", "x": None, "y": None, "r": None, "category": "pattern", "description": "未传完坐标"},
            ],
        }
        res = verify_spot_diff_checklist(bad_082)
        self.assertFalse(res["ok"])
        joined = "\n".join(res["errors"])
        self.assertIn("MISSING_FIELD", joined)
        self.assertIn("QUOTA_ADD_FLIP_HIGH", joined)
        self.assertIn("QUOTA_LENGTH_LOW", joined)

    def test_pos_001_iggy_full_enum_cumulative_vs_single_spend(self) -> None:
        # Path A: two small purchases 18 + 20 = 38 (highest cumulative = 38, max single = 20)
        # Path B: one big coat 32 + 0 = 32 (lower cumulative = 32, but highest single purchase = 32!)
        spec = {
            "start": "day1",
            "assert_max_cumulative_cost": 38,
            "assert_max_single_cost": 32,
            "nodes": [
                {
                    "id": "day1",
                    "choices": [
                        {"label": "买二手厚外套", "cost": 32, "next": "day2_warm"},
                        {"label": "买围巾和暖贴", "cost": 18, "next": "day2_cold"},
                    ],
                },
                {
                    "id": "day2_warm",
                    "choices": [{"label": "走路省钱", "cost": 0, "next": "end_ok"}],
                },
                {
                    "id": "day2_cold",
                    "choices": [{"label": "补买二手电热毯", "cost": 20, "next": "end_ok"}],
                },
                {"id": "end_ok", "is_ending": True},
            ],
        }
        rep = verify_story_spec(spec)
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.stats["enumerated_complete_paths"], 2)
        self.assertEqual(rep.stats["max_cumulative_cost"], 38.0)
        self.assertEqual(rep.stats["max_single_step_cost"], 32.0)

    def test_err_004b_contradictory_signoff_without_fulltext(self) -> None:
        bad_signoff = {
            "approved": True,
            "fulltext_verified": False,
            "prior_missing_material_noted": True,
            "supplement_source_id": "",
            "verified_detail_fields": [],
        }
        res = verify_review_signoff(bad_signoff)
        self.assertFalse(res["ok"])
        joined = "\n".join(res["errors"])
        self.assertIn("SIGNOFF_WITHOUT_FULLTEXT", joined)
        self.assertIn("CONTRADICTORY_SIGNOFF", joined)


if __name__ == "__main__":
    unittest.main()
