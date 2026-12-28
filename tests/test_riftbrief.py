"""Automated unit tests for RiftBrief backend, STL 2026 GRID zstd loader, and fallback."""

import unittest

from engine.fearless_engine import (
    analyze_fearless_draft,
    build_macro_scouting_brief,
    compute_fearless_locked,
)
from engine.grid_client import GridClient
from engine.pro_dataset import OPPONENT_PROFILES
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus


class RiftBriefEngineTests(unittest.TestCase):
    def test_snapshot_fearless_locks_and_pinch_in_game_4(self):
        history = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"]
        locked = compute_fearless_locked(history)
        self.assertEqual(len(locked), 30)

        result = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=history,
            current_bans=[],
            c9_picks=[],
            opp_picks=[],
            c9_side="BLUE",
            corpus=None,
        )
        self.assertEqual(result["game_number"], 4)
        top_pinches = [p for p in result["pinch_alerts"] if p["role"] == "TOP"]
        self.assertEqual(len(top_pinches), 1)
        self.assertEqual(top_pinches[0]["target_champ"], "renekton")

    def test_official_stl_2026_corpus_if_present(self):
        corpus = StlGridCorpus()
        if not corpus.available:
            self.skipTest("STL_DATA_DIR not cloned in test environment")

        self.assertEqual(len(corpus.champions), 155)
        self.assertGreaterEqual(len(corpus.games_by_team[C9_TEAM_ID]), 140)

        # Verify Cloud9 Kia active 2026 roster roles (Thanatos, Blaber, Loki, Tactical, Vulcan)
        c9_pools = corpus.get_active_roster_pools(C9_TEAM_ID)
        c9_names = {c9_pools[r]["player"] for r in ("TOP", "JGL", "MID", "BOT", "SUP")}
        self.assertIn("Blaber", c9_names)
        self.assertIn("Thanatos", c9_names)
        self.assertIn("Vulcan", c9_names)

        # Verify real zstd telemetry scouting brief for Team Liquid Alienware (47363)
        scout = build_macro_scouting_brief("47363", corpus=corpus)
        self.assertEqual(scout["source"], "official_stl_2026_zst")
        self.assertEqual(len(scout["headline_bullets"]), 4)
        self.assertGreater(scout["telemetry_games"], 10)

        # Verify real 4-game Bo5 series 3000374 (Team Liquid Alienware vs Cloud9 Kia)
        hist = corpus.get_series_fearless_history("3000374", "47363")
        self.assertEqual(len(hist), 4)
        draft = analyze_fearless_draft(
            opponent_id="47363",
            previous_games=hist[:3],
            current_bans=[],
            c9_picks=[],
            opp_picks=[],
            c9_side="BLUE",
            corpus=corpus,
        )
        self.assertEqual(draft["data_source"], "official_stl_2026_zst")
        self.assertEqual(draft["game_number"], 4)
        self.assertEqual(draft["fearless_locked_count"], 30)
        self.assertEqual(len(draft["recommended_bans"]), 3)
        self.assertEqual(len(draft["recommended_picks"]), 4)

    def test_grid_client_fallback_when_no_key(self):
        client = GridClient(api_key="")
        self.assertFalse(client.has_key)
        series = client.fetch_recent_lol_series()
        self.assertEqual(series["source"], "pro_snapshot_fallback")


if __name__ == "__main__":
    unittest.main()
