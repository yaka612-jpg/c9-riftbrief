"""Automated unit tests for RiftBrief Blueprint B 20-Turn Fearless Draft Simulator."""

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
        bans = [s for s in PRO_DRAFT_SEQUENCE if s[1] == "BAN"]
        picks = [s for s in PRO_DRAFT_SEQUENCE if s[1] == "PICK"]
        self.assertEqual(len(bans), 10)
        self.assertEqual(len(picks), 10)

    def test_20_turn_auto_simulation_completes_without_duplicate_or_locked_picks(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]
        locked = set(compute_fearless_locked(history))
        self.assertEqual(len(locked), 30)

        actions = []
        for step in range(20):
            state = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=history,
                c9_side="BLUE",
                draft_actions=actions,
                corpus=None,
            )
            self.assertFalse(state["turn"]["complete"])
            self.assertEqual(state["turn"]["index"], step)
            if state["turn"]["actor"] == "C9":
                chosen = state["top_cards"][0]["id"]
            else:
                chosen = state["opponent_ai_move"]["champ_id"]
            self.assertNotIn(chosen, locked)
            self.assertNotIn(chosen, {a["champ_id"] for a in actions})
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
            corpus=None,
        )
        self.assertTrue(final_state["turn"]["complete"])
        self.assertEqual(len(final_state["blue_bans"]), 5)
        self.assertEqual(len(final_state["red_bans"]), 5)
        self.assertTrue(all(s["picked"] for s in final_state["c9_slots"]))
        self.assertTrue(all(s["picked"] for s in final_state["opp_slots"]))

    def test_official_stl_2026_corpus_portraits_and_opponent_ai(self):
        corpus = StlGridCorpus()
        if not corpus.available:
            self.skipTest("STL_DATA_DIR not cloned in test environment")

        self.assertEqual(len(corpus.champions), 155)
        self.assertTrue(all(c["icon"].endswith(".png") for c in corpus.champions))

        hist = corpus.get_series_fearless_history("3000374", "47363")
        state = analyze_fearless_draft(
            opponent_id="47363",
            previous_games=hist[:3],
            c9_side="RED",  # Opponent (Blue) acts first on Turn 0 -> must produce opponent_ai_move!
            draft_actions=[],
            corpus=corpus,
        )
        self.assertEqual(state["turn"]["actor"], "OPPONENT")
        self.assertIsNotNone(state["opponent_ai_move"])
        self.assertEqual(len(state["c9_slots"]), 5)
        self.assertEqual(len(state["opp_slots"]), 5)


if __name__ == "__main__":
    unittest.main()
