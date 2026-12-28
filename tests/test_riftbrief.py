"""Automated unit tests for RiftBrief Win-Rate Advisor, Denial Playbook & Bo3/Bo5 Planner."""

import unittest

from engine.fearless_engine import (
    PRO_DRAFT_SEQUENCE,
    analyze_fearless_draft,
    auto_simulate_draft_scope,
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


    def test_live_whole_line_auto_adapts_when_planned_pick_is_stolen_or_banned(self):
        initial = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[],
            corpus=None,
        )
        wl0 = initial["live_whole_line"]
        self.assertEqual(len(wl0["lineup"]), 5)
        self.assertEqual(len(wl0["bans"]), 5)
        planned_ids_0 = {s["id"] for s in wl0["lineup"]}
        ban_ids_0 = {b["id"] for b in wl0["bans"]}
        # Ban line must never overlap with planned 5-man pickup line
        self.assertTrue(planned_ids_0.isdisjoint(ban_ids_0))

        # Now simulate Opponent banning Cloud9's planned TOP champion!
        planned_top = next(s["id"] for s in wl0["lineup"] if s["role"] == "TOP")
        after_ban = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[
                {"side": "BLUE", "action": "BAN", "champ_id": wl0["bans"][0]["id"]},
                {"side": "RED", "action": "BAN", "champ_id": planned_top},
            ],
            corpus=None,
        )
        wl1 = after_ban["live_whole_line"]
        new_top = next(s["id"] for s in wl1["lineup"] if s["role"] == "TOP")
        self.assertNotEqual(new_top, planned_top)
        self.assertEqual(len({s["id"] for s in wl1["lineup"]}), 5)

    def test_ai_full_auto_current_bo3_and_bo5_fearless_integrity(self):
        # 1. CURRENT match from mid-draft (2 actions already locked -> completes all 20 turns)
        cur = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[
                {"side": "BLUE", "action": "BAN", "champ_id": "azir"},
                {"side": "RED", "action": "BAN", "champ_id": "rumble"},
            ],
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(cur["matches_simulated"], 1)
        self.assertEqual(cur["total_turns_simulated"], 20)
        self.assertTrue(cur["final_state"]["turn"]["complete"])

        # 2. Full BO3 Hard Fearless (3 matches = 60 turns, 30 unique champions picked)
        bo3 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            c9_side="RED",
            scope="BO3",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(bo3["matches_simulated"], 3)
        self.assertEqual(bo3["total_turns_simulated"], 60)
        self.assertEqual(bo3["unique_total_picks"], 30)

        # 3. Full BO5 Hard Fearless (5 matches = 100 turns, 50 unique champions picked!)
        bo5 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            c9_side="BLUE",
            scope="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(bo5["matches_simulated"], 5)
        self.assertEqual(bo5["total_turns_simulated"], 100)
        self.assertEqual(bo5["unique_total_picks"], 50)
        self.assertEqual(bo5["matches"][4]["fearless_locked_count"], 40)

        # 4. Full BO5 Soft Fearless (25 unique Cloud9 picks across 5 games)
        bo5_soft = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            c9_side="BLUE",
            scope="BO5",
            fearless_mode="SOFT",
            corpus=None,
        )
        self.assertEqual(bo5_soft["matches_simulated"], 5)
        self.assertEqual(bo5_soft["unique_c9_picks"], 25)
        self.assertEqual(bo5_soft["matches"][4]["c9_locked_count"], 20)

    def test_best_move_single_and_ai_suggestion_syncs_with_bo3_bo5_plan(self):
        for fmt, expected_games in (("BO3", 3), ("BO5", 5)):
            st0 = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=[],
                c9_side="BLUE",
                draft_actions=[],
                series_format=fmt,
                corpus=None,
            )
            self.assertIsNotNone(st0["best_move"])
            sug_ids_0 = [s["id"] for s in st0["live_whole_line"]["lineup"]]
            plan_g1_ids_0 = [p["id"] for p in st0["series_roadmap"][0]["picks"]]
            # Current match in Bo3/Bo5 Plan must match AI Suggestion 1-for-1
            self.assertEqual(sug_ids_0, plan_g1_ids_0)
            self.assertEqual(len(st0["series_roadmap"]), expected_games)

            # Banning G1's suggested TOP pick must dynamically update BOTH AI Suggestion and Bo3/Bo5 Plan G1,
            # while maintaining zero duplicate Cloud9 picks across the entire Bo3/Bo5 series!
            banned_top = sug_ids_0[0]
            st1 = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=[],
                c9_side="BLUE",
                draft_actions=[
                    {"side": "BLUE", "action": "BAN", "champ_id": st0["best_move"]["id"]},
                    {"side": "RED", "action": "BAN", "champ_id": banned_top},
                ],
                series_format=fmt,
                corpus=None,
            )
            sug_ids_1 = [s["id"] for s in st1["live_whole_line"]["lineup"]]
            plan_g1_ids_1 = [p["id"] for p in st1["series_roadmap"][0]["picks"]]
            self.assertNotIn(banned_top, sug_ids_1)
            self.assertEqual(sug_ids_1, plan_g1_ids_1)

            all_series_c9_picks = [
                p["id"] for m in st1["series_roadmap"] for p in m["picks"]
            ]
            self.assertEqual(len(all_series_c9_picks), len(set(all_series_c9_picks)))


if __name__ == "__main__":
    unittest.main()
