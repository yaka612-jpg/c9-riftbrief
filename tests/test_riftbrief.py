"""Automated unit tests for RiftBrief Win-Rate Advisor, Denial Playbook & Bo3/Bo5 Planner."""

import json
import shutil
import subprocess
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from engine.fearless_engine import (
    PRO_DRAFT_SEQUENCE,
    analyze_fearless_draft,
    auto_simulate_draft_scope,
    build_macro_scouting_brief,
    compute_fearless_locked,
)
from engine.grid_client import GridClient
from engine.pro_dataset import CHAMP_BY_ID, OPPONENT_PROFILES
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus
from server import RiftBriefHandler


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

    def test_edge_cases_unknown_opponent_red_side_and_invalid_actions(self):
        # Unknown opponent ID + RED side + malformed draft_actions entries
        st = analyze_fearless_draft(
            opponent_id="nonexistent_team_id",
            previous_games=[{"game": 1, "c9_picks": ["invalid_slug", "gnar"], "opp_picks": ["ksante"]}],
            c9_side="RED",
            draft_actions=[
                {"side": "BLUE", "action": "BAN", "champ_id": "not_a_real_champ"},
                {"side": "BLUE", "action": "BAN", "champ_id": "azir"},
            ],
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(st["c9_side"], "RED")
        self.assertEqual(st["opp_side"], "BLUE")
        self.assertEqual(st["fearless_locked_count"], 2)  # gnar + ksante only
        self.assertEqual(len(st["blue_bans"]), 1)  # invalid champ ignored cleanly
        self.assertEqual(len(st["available_champions"]), 155)

        # Verify all fallback opponent profiles & scouting brief fallback
        for opp_key in ("tl_lta", "fly_lta", "100t_lta"):
            self.assertIn(opp_key, OPPONENT_PROFILES)
            brief = build_macro_scouting_brief(opp_key, corpus=None)
            self.assertEqual(brief["opponent_id"], opp_key)
            self.assertEqual(len(brief["headline_bullets"]), 4)

    def test_grid_client_offline_fallback_and_key_toggle(self):
        client = GridClient(api_key="")
        self.assertFalse(client.has_key)
        res = client.fetch_recent_lol_series(limit=3)
        self.assertEqual(res["source"], "pro_snapshot_fallback")
        self.assertGreaterEqual(len(res["series"]), 1)

        client.set_runtime_key("test_dummy_key", tier="commercial")
        self.assertTrue(client.has_key)
        self.assertIn("api.grid.gg", client.central_url)
        client.set_runtime_key("", tier="open")
        self.assertFalse(client.has_key)

    def test_standalone_web_demo_js_bo5_fearless_parity(self):
        node_bin = shutil.which("node") or "/Users/charles/.nvm/versions/node/v22.24.0/bin/node"
        if not Path(node_bin).is_file():
            self.skipTest("Node.js not available in test environment")

        js_path = Path(__file__).resolve().parent.parent / "static" / "standalone_demo.js"
        script = (
            f"const demo = require({json.dumps(str(js_path))});"
            "const st = demo.handle('/api/status');"
            "const sim = demo.handle('/api/draft/auto_simulate', {body: JSON.stringify({opponent_id:'fly_lta', c9_side:'BLUE', scope:'BO5', fearless_mode:'HARD'})});"
            "const allPicks = sim.matches.flatMap(m => m.history_entry.c9_picks.concat(m.history_entry.opp_picks));"
            "console.log(JSON.stringify({champs: st.champion_count, opps: st.opponents.length, turns: sim.total_turns_simulated, uniquePicks: new Set(allPicks).size, totalPicks: allPicks.length}));"
        )
        proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
        out = json.loads(proc.stdout.strip())
        self.assertEqual(out["champs"], 155)
        self.assertEqual(out["opps"], 3)
        self.assertEqual(out["turns"], 100)
        self.assertEqual(out["totalPicks"], 50)
        self.assertEqual(out["uniquePicks"], 50)

    def test_deep_5_game_step_invariants_python_and_standalone_js(self):
        for opp_key in ("tl_lta", "fly_lta"):
            prev = []
            for g in range(1, 6):
                actions = []
                for _ in range(20):
                    st = analyze_fearless_draft(
                        opponent_id=opp_key,
                        previous_games=prev,
                        c9_side="BLUE",
                        draft_actions=actions,
                        series_format="BO5",
                        fearless_mode="HARD",
                        corpus=None,
                    )
                    wl = st["live_whole_line"]
                    self.assertIsNotNone(st["best_move"])
                    self.assertEqual(len(wl["lineup"]), 5)
                    self.assertEqual(len(wl["bans"]), 5)
                    if st["turn"]["actor"] == "C9":
                        self.assertEqual(st["best_move"]["id"], wl["next_move"]["id"])
                        if st["turn"]["action"] == "BAN":
                            lineup_ids = {s["id"] for s in wl["lineup"]}
                            self.assertNotIn(st["best_move"]["id"], lineup_ids)
                    chosen = (
                        st["best_move"]["id"]
                        if st["turn"]["actor"] == "C9"
                        else st["opponent_ai_move"]["champ_id"]
                    )
                    actions.append(
                        {"side": st["turn"]["side"], "action": st["turn"]["action"], "champ_id": chosen}
                    )
                fin = analyze_fearless_draft(
                    opponent_id=opp_key,
                    previous_games=prev,
                    c9_side="BLUE",
                    draft_actions=actions,
                    series_format="BO5",
                    fearless_mode="HARD",
                    corpus=None,
                )
                prev.append(
                    {
                        "game": g,
                        "c9_picks": [s["champ_id"] for s in fin["c9_slots"] if s["champ_id"]],
                        "opp_picks": [s["champ_id"] for s in fin["opp_slots"] if s["champ_id"]],
                    }
                )

        node_bin = shutil.which("node") or "/Users/charles/.nvm/versions/node/v22.24.0/bin/node"
        if Path(node_bin).is_file():
            js_path = Path(__file__).resolve().parent.parent / "static" / "standalone_demo.js"
            script = (
                f"const demo = require({json.dumps(str(js_path))});"
                "const scout = demo.handle('/api/scouting?opponent=tl_lta');"
                "const hist = demo.handle('/api/series_history?opponent=tl_lta').games;"
                "let prev = hist.slice(0, 3); let actions = [];"
                "for (let i = 0; i < 20; i++) {"
                "  const st = demo.handle('/api/draft/analyze', {body: JSON.stringify({opponent_id:'tl_lta', previous_games: prev, c9_side:'BLUE', draft_actions: actions, series_format:'BO5', fearless_mode:'HARD'})});"
                "  if (!st.best_move) throw new Error('null best_move at step ' + (i+1));"
                "  if (st.live_whole_line.bans.length !== 5 || st.live_whole_line.lineup.length !== 5) throw new Error('bad AI suggestion counts');"
                "  if (st.turn.actor === 'C9' && st.turn.action === 'BAN' && st.live_whole_line.lineup.some(s => s.id === st.best_move.id)) throw new Error('self-ban conflict');"
                "  const cid = st.turn.actor === 'C9' ? st.best_move.id : st.opponent_ai_move.champ_id;"
                "  actions.push({side: st.turn.side, action: st.turn.action, champ_id: cid});"
                "}"
                "const stNames = demo.handle('/api/draft/analyze', {body: JSON.stringify({opponent_id:'tl_lta'})}).available_champions;"
                "const nameMap = Object.fromEntries(stNames.map(c => [c.id, c.name]));"
                "console.log(JSON.stringify({scoutBullets: scout.headline_bullets.length, lee: nameMap.leesin, mundo: nameMap.drmundo, tf: nameMap.twistedfate}));"
            )
            proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
            out = json.loads(proc.stdout.strip())
            self.assertEqual(out["scoutBullets"], 4)
            self.assertEqual(out["lee"], "Lee Sin")
            self.assertEqual(out["mundo"], "Dr. Mundo")
            self.assertEqual(out["tf"], "Twisted Fate")

    def test_display_names_dedup_actions_and_comfort_flex_roles(self):
        expected_names = {
            "aurelionsol": "Aurelion Sol",
            "chogath": "Cho'Gath",
            "drmundo": "Dr. Mundo",
            "jarvaniv": "Jarvan IV",
            "khazix": "Kha'Zix",
            "kogmaw": "Kog'Maw",
            "leblanc": "LeBlanc",
            "leesin": "Lee Sin",
            "reksai": "Rek'Sai",
            "tahmkench": "Tahm Kench",
            "twistedfate": "Twisted Fate",
        }
        for slug, disp in expected_names.items():
            self.assertEqual(CHAMP_BY_ID[slug]["name"], disp)

        # Duplicate and invalid draft_actions should deduplicate and align turn_index cleanly
        st_dup = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[
                {"side": "BLUE", "action": "BAN", "champ_id": "invalid_champ"},
                {"side": "BLUE", "action": "BAN", "champ_id": "azir"},
                {"side": "BLUE", "action": "BAN", "champ_id": "azir"},
            ],
            corpus=None,
        )
        self.assertEqual(st_dup["turn"]["index"], 1)
        self.assertEqual(st_dup["turn"]["side"], "RED")
        self.assertEqual(len(st_dup["blue_bans"]), 1)

        corpus = StlGridCorpus()
        if corpus.available:
            # Verify off-meta comfort pick (Tactical Cassiopeia BOT) lands on BOT instead of MID
            st_cass = analyze_fearless_draft(
                opponent_id="47363",
                previous_games=[],
                c9_side="BLUE",
                draft_actions=[
                    {"side": "BLUE", "action": "BAN", "champ_id": "azir"},
                    {"side": "RED", "action": "BAN", "champ_id": "vi"},
                    {"side": "BLUE", "action": "BAN", "champ_id": "ahri"},
                    {"side": "RED", "action": "BAN", "champ_id": "wukong"},
                    {"side": "BLUE", "action": "BAN", "champ_id": "yone"},
                    {"side": "RED", "action": "BAN", "champ_id": "sejuani"},
                    {"side": "BLUE", "action": "PICK", "champ_id": "cassiopeia"},
                ],
                corpus=corpus,
            )
            bot_slot = next(s for s in st_cass["c9_slots"] if s["role"] == "BOT")
            self.assertEqual(bot_slot["champ_id"], "cassiopeia")

            # Verify every selectable opponent has clean 5v5 series history (zero 10-vs-0 Soft Fearless splits)
            for opp in corpus.list_selectable_opponents():
                for s in corpus.list_notable_series(opp["id"])[:2]:
                    hist = corpus.get_series_fearless_history(s["series_id"], opp["id"])
                    for g in hist:
                        self.assertEqual(len(g["c9_picks"]), 5)
                        self.assertEqual(len(g["opp_picks"]), 5)

    def test_http_server_malformed_json_and_path_safety(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), RiftBriefHandler)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            for bad_payload in (b"{malformed", b"[]"):
                req = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/draft/analyze",
                    data=bad_payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx:
                    urllib.request.urlopen(req, timeout=3)
                self.assertEqual(ctx.exception.code, 400)
                ctx.exception.close()

            with self.assertRaises(urllib.error.HTTPError) as ctx404:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/../server.py", timeout=3)
            self.assertEqual(ctx404.exception.code, 404)
            ctx404.exception.close()
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()
