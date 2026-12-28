"""Automated unit tests for RiftBrief backend and GRID GraphQL client."""

import unittest

from engine.fearless_engine import (
    analyze_fearless_draft,
    build_macro_scouting_brief,
    compute_fearless_locked,
)
from engine.grid_client import GridClient
from engine.pro_dataset import OPPONENT_PROFILES


class RiftBriefEngineTests(unittest.TestCase):
    def test_fearless_locks_accumulate_across_bo5_games(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]
        locked = compute_fearless_locked(history)
        # 3 completed games * 10 unique picks = 30 locked champions
        self.assertEqual(len(locked), 30)
        self.assertIn("rumble", locked)
        self.assertIn("ksante", locked)

    def test_role_pinch_detected_in_game_4(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]
        result = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=history,
            current_bans=[],
            c9_picks=[],
            opp_picks=[],
            c9_side="BLUE",
        )
        self.assertEqual(result["game_number"], 4)
        self.assertEqual(result["fearless_locked_count"], 30)
        # Impact already lost K'Sante (G1), Rumble (G2), Ornn (G3) -> only Renekton (A-tier) remains!
        top_pinches = [p for p in result["pinch_alerts"] if p["role"] == "TOP"]
        self.assertEqual(len(top_pinches), 1)
        self.assertEqual(top_pinches[0]["severity"], "CRITICAL_PINCH")
        self.assertEqual(top_pinches[0]["target_champ"], "renekton")

    def test_macro_scouting_returns_four_concise_bullets(self):
        scout = build_macro_scouting_brief("tl_lta")
        self.assertEqual(len(scout["headline_bullets"]), 4)
        for item in scout["headline_bullets"]:
            self.assertTrue(item["label"])
            self.assertTrue(item["detail"])

    def test_grid_client_fallback_when_no_key(self):
        client = GridClient(api_key="")
        self.assertFalse(client.has_key)
        series = client.fetch_recent_lol_series()
        self.assertEqual(series["source"], "pro_snapshot_fallback")
        self.assertGreaterEqual(len(series["series"]), 2)


if __name__ == "__main__":
    unittest.main()
