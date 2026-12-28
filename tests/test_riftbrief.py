"""Automated unit tests for RiftBrief Win-Rate Advisor, Denial Playbook & Bo3/Bo5 Planner."""

import unittest

from engine.fearless_engine import (
    PRO_DRAFT_SEQUENCE,
    analyze_fearless_draft,
    compute_fearless_locked,
)
from engine.pro_dataset import OPPONENT_PROFILES
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus


class RiftBriefBlueprintBTests(unittest.TestCase):
    def test_pro_draft_sequence_has_20_official_steps(self):
        self.assertEqual(len(PRO_DRAFT_SEQUENCE), 20)

    def test_opening_highest_wr_denial_and_bo3_bo5_roadmaps(self):
        for fmt, expected_len in (("BO3", 3), ("BO5", 5)):
            state = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=[],
                c9_side="BLUE",
                draft_actions=[],
                series_format=fmt,
                corpus=None,
            )
            self.assertEqual(state["series_format"], fmt)
            self.assertEqual(len(state["series_roadmap"]), expected_len)
            self.assertGreaterEqual(len(state["opening_advice"]["highest_wr_bans"]), 3)
            self.assertGreaterEqual(len(state["opening_advice"]["highest_wr_picks"]), 3)
            self.assertEqual(len(state["denial_playbook"]), 3)

            # Verify zero duplicate Cloud9 picks across all planned matches in Bo3 / Bo5
            all_planned_picks = [
                p["id"]
                for m in state["series_roadmap"]
                for p in m["picks"]
            ]
            self.assertEqual(len(all_planned_picks), len(set(all_planned_picks)))

    def test_20_turn_auto_simulation_completes_cleanly(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]
        locked = set(compute_fearless_locked(history))
        actions = []
        for _ in range(20):
            state = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=history,
                c9_side="BLUE",
                draft_actions=actions,
                series_format="BO5",
                corpus=None,
            )
            chosen = (
                state["top_cards"][0]["id"]
                if state["turn"]["actor"] == "C9"
                else state["opponent_ai_move"]["champ_id"]
            )
            self.assertNotIn(chosen, locked)
            actions.append(
                {
                    "side": state["turn"]["side"],
                    "action": state["turn"]["action"],
                    "champ_id": chosen,
                }
            )

        final_state = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=history,
            c9_side="BLUE",
            draft_actions=actions,
            series_format="BO5",
            corpus=None,
        )
        self.assertTrue(final_state["turn"]["complete"])
        self.assertTrue(30 <= final_state["projected_c9_wr"] <= 80)

    def test_official_stl_2026_corpus_bo3_and_bo5(self):
        corpus = StlGridCorpus()
        if not corpus.available:
            self.skipTest("STL_DATA_DIR not cloned in test environment")

        hist = corpus.get_series_fearless_history("3000374", "47363")
        st_bo3 = analyze_fearless_draft(
            opponent_id="47363",
            previous_games=hist[:1],
            c9_side="BLUE",
            draft_actions=[],
            series_format="BO3",
            corpus=corpus,
        )
        self.assertEqual(len(st_bo3["series_roadmap"]), 3)
        self.assertEqual(len(st_bo3["denial_playbook"]), 3)


    def test_soft_vs_hard_fearless_mode_counts(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]  # 3 games
        hard_state = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=history,
            c9_side="BLUE",
            draft_actions=[],
            fearless_mode="HARD",
            corpus=None,
        )
        soft_state = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=history,
            c9_side="BLUE",
            draft_actions=[],
            fearless_mode="SOFT",
            corpus=None,
        )
        self.assertEqual(hard_state["c9_locked_count"], 30)
        self.assertEqual(soft_state["c9_locked_count"], 15)
        self.assertEqual(soft_state["opp_locked_count"], 15)


if __name__ == "__main__":
    unittest.main()
