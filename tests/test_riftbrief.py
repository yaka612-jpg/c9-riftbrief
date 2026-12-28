"""Automated unit tests for RiftBrief Win-Rate Advisor, Denial Playbook & Bo3/Bo5 Planner."""

import io
import json
import shutil
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stderr
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from unittest.mock import patch

import engine.stl_loader as stl_loader_mod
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


def _find_node_binary() -> Optional[str]:
    found = shutil.which("node")
    if found and Path(found).is_file():
        return found
    nvm_root = Path.home() / ".nvm" / "versions" / "node"
    if nvm_root.is_dir():
        candidates = sorted(nvm_root.glob("*/bin/node"))
        if candidates:
            return str(candidates[-1])
    for candidate in ("/opt/homebrew/bin/node", "/usr/local/bin/node"):
        if Path(candidate).is_file():
            return candidate
    return None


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
        node_bin = _find_node_binary()
        if not node_bin:
            self.skipTest("Node.js not available in test environment")

        static_dir = Path(__file__).resolve().parent.parent / "static"
        js_path = static_dir / "standalone_demo.js"
        html_path = static_dir / "index.html"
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

        # Verify RED SIDE Step 2 Undo rewinds cleanly to Step 1 Manual Mode without soft-locking clicks
        ui_script = f"""
const fs = require("fs");
const vm = require("vm");
const html = fs.readFileSync({json.dumps(str(html_path))}, "utf8");
const demoCode = fs.readFileSync({json.dumps(str(js_path))}, "utf8");
const scripts = [...html.matchAll(/<script>([\\s\\S]*?)<\\/script>/g)].map(m => m[1]);
const inlineJs = scripts[scripts.length - 1];
function makeEl(id = "") {{
  const classes = new Set();
  const attrs = {{}};
  const el = {{
    id, value: "", textContent: "", innerHTML: "", src: "", disabled: false,
    style: {{}}, dataset: {{}}, options: [], children: [],
    classList: {{
      add: (...c) => c.forEach(x => classes.add(x)),
      remove: (...c) => c.forEach(x => classes.delete(x)),
      toggle: (c, f) => {{ const on = f === undefined ? !classes.has(c) : Boolean(f); if (on) classes.add(c); else classes.delete(c); return on; }},
      contains: c => classes.has(c)
    }},
    setAttribute: (k, v) => {{ attrs[k] = String(v); }},
    getAttribute: k => attrs[k] ?? null,
    appendChild: child => {{
      el.children.push(child);
      if (child.tag === "OPTGROUP") child._parentSel = el;
      if (child.tag === "OPTION") el.options.push(child);
      if (el._parentSel && child.tag === "OPTION") el._parentSel.options.push(child);
      return child;
    }},
    contains: () => false
  }};
  return el;
}}
const els = {{}};
const getEl = id => (els[id] || (els[id] = makeEl(id)));
let timers = [];
let fetchDelayed = false;
let pendingResolves = [];
const sandbox = {{
  console, Math, Date, JSON, Promise, Set, Map, Array, Object, String, Number, Boolean, RegExp, URL, Error,
  encodeURIComponent, decodeURIComponent, parseInt, parseFloat, isFinite,
  location: {{ hostname: "localhost", protocol: "http:" }},
  localStorage: {{ getItem: () => null, setItem: () => {{}} }},
  fetch: (url, opts) => {{
    const resObj = sandbox.RiftBriefStandalone.handle(url, opts);
    if (!fetchDelayed) {{
      return Promise.resolve({{ ok: true, headers: {{ get: () => "application/json" }}, json: async () => resObj }});
    }}
    return new Promise(resolve => {{
      pendingResolves.push(() => resolve({{ ok: true, headers: {{ get: () => "application/json" }}, json: async () => resObj }}));
    }});
  }},
  setTimeout: (fn, ms) => {{ const t = {{ fn, ms, cleared: false }}; timers.push(t); return t; }},
  clearTimeout: t => {{ if (t) t.cleared = true; }},
  document: {{
    getElementById: getEl,
    querySelectorAll: () => [],
    createElement: tag => {{ const e = makeEl(); e.tag = tag.toUpperCase(); return e; }},
    addEventListener: () => {{}}
  }}
}};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(demoCode, sandbox);
vm.runInContext(inlineJs + "\\n;window.__t = {{ flipC9Side, undoLastAction, selectGridPreview, confirmPreviewLock, lockChampion, setAutoAi, toggleHideLocked, st: () => ({{ c9Side, autoOpponentAi, previewChampId, draftActions: draftActions.slice(), latestState }}) }};", sandbox);
(async () => {{
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));
  sandbox.__t.flipC9Side();
  await new Promise(r => setImmediate(r));
  const aiTimer = timers.find(t => !t.cleared && t.ms === 460);
  await aiTimer.fn();
  const sBefore = sandbox.__t.st();
  timers = [];
  sandbox.__t.undoLastAction();
  await new Promise(r => setImmediate(r));
  const sUndo = sandbox.__t.st();
  const subUndo = getEl("turnSub").textContent;
  const advUndo = getEl("advisorBody").innerHTML;
  const manualActive = getEl("ai_MANUAL").classList.contains("active");
  const autoActive = getEl("ai_AUTO").classList.contains("active");
  const avail = sUndo.latestState.available_champions.find(c => !c.unavailable);

  // Toggling Auto AI while a preview tile is open on Opponent turn must close confirmBar cleanly
  sandbox.__t.selectGridPreview(avail);
  const confirmOpenBeforeAuto = getEl("confirmBar").classList.contains("open");
  sandbox.__t.setAutoAi(true);
  const confirmOpenAfterAuto = getEl("confirmBar").classList.contains("open");
  const previewAfterAuto = sandbox.__t.st().previewChampId;
  sandbox.__t.setAutoAi(false);
  timers = [];

  // Delayed in-flight lockChampion + mid-flight setAutoAi(true) must never schedule duplicate AI move
  fetchDelayed = true;
  const lockP = sandbox.__t.lockChampion(avail.id);
  sandbox.__t.setAutoAi(true);
  const midFlightAiTimers = timers.filter(t => !t.cleared && t.ms === 460).length;
  fetchDelayed = false;
  while (pendingResolves.length) pendingResolves.shift()();
  await lockP;
  sandbox.__t.setAutoAi(false);

  const sLocked = sandbox.__t.st();
  sandbox.__t.toggleHideLocked();
  const ariaAfterToggle = getEl("hideLockedSwitch").getAttribute("aria-checked");
  console.log(JSON.stringify({{
    stepBefore: sBefore.latestState.turn.step_number,
    stepUndo: sUndo.latestState.turn.step_number,
    lenUndo: sUndo.draftActions.length,
    autoUndo: sUndo.autoOpponentAi,
    manualActive,
    autoActive,
    subUndo,
    hasThinking: advUndo.includes("Opponent AI Thinking"),
    hasManualBan: advUndo.includes("Manual Ban"),
    confirmOpenBeforeAuto,
    confirmOpenAfterAuto,
    previewAfterAuto,
    midFlightAiTimers,
    stepLocked: sLocked.latestState.turn.step_number,
    lockedId: sLocked.draftActions[0].champ_id,
    availId: avail.id,
    ariaAfterToggle
  }}));
}})();
"""
        ui_proc = subprocess.run([node_bin, "-e", ui_script], capture_output=True, text=True, check=True)
        ui_out = json.loads(ui_proc.stdout.strip())
        self.assertEqual(ui_out["stepBefore"], 2)
        self.assertEqual(ui_out["stepUndo"], 1)
        self.assertEqual(ui_out["lenUndo"], 0)
        self.assertFalse(ui_out["autoUndo"])
        self.assertTrue(ui_out["manualActive"])
        self.assertFalse(ui_out["autoActive"])
        self.assertIn("Manual Mode", ui_out["subUndo"])
        self.assertFalse(ui_out["hasThinking"])
        self.assertTrue(ui_out["hasManualBan"])
        self.assertTrue(ui_out["confirmOpenBeforeAuto"])
        self.assertFalse(ui_out["confirmOpenAfterAuto"])
        self.assertIsNone(ui_out["previewAfterAuto"])
        self.assertEqual(ui_out["midFlightAiTimers"], 0)
        self.assertEqual(ui_out["stepLocked"], 2)
        self.assertEqual(ui_out["lockedId"], ui_out["availId"])
        self.assertEqual(ui_out["ariaAfterToggle"], "false")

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

        node_bin = _find_node_binary()
        if node_bin:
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

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/favicon.ico", timeout=3) as fav_resp:
                self.assertEqual(fav_resp.status, 200)
                self.assertIn("image/svg+xml", fav_resp.headers.get("Content-Type", ""))

            sim_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/draft/auto_simulate",
                data=json.dumps(
                    {
                        "opponent_id": "tl_lta",
                        "previous_games": [],
                        "c9_side": "RED",
                        "draft_actions": "not_a_list",
                        "scope": "CURRENT",
                        "series_format": "BO5",
                        "fearless_mode": "HARD",
                        "game_number": 4,
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(sim_req, timeout=5) as sim_resp:
                self.assertEqual(sim_resp.status, 200)
                sim_data = json.loads(sim_resp.read().decode("utf-8"))
                self.assertTrue(sim_data["final_state"]["turn"]["complete"])
                self.assertEqual(sim_data["final_state"]["game_number"], 4)
                self.assertEqual(sim_data["final_state"]["c9_locked_count"], 30)
                self.assertEqual(sim_data["total_turns_simulated"], 20)
                self.assertEqual(len(sim_data["completed_history"]), 4)

            legacy_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/draft/analyze",
                data=json.dumps(
                    {
                        "opponent_id": "tl_lta",
                        "c9_picks": 123,
                        "opp_picks": 456,
                        "current_bans": 789,
                        "game_number": False,
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(legacy_req, timeout=5) as leg_resp:
                self.assertEqual(leg_resp.status, 200)
                leg_data = json.loads(leg_resp.read().decode("utf-8"))
                self.assertEqual(leg_data["turn"]["step_number"], 1)
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_unplayed_later_game_tabs_sync_g1_to_g5_and_null_history_safety(self):
        # Nullish / malformed entries in previous_games must never crash Python or standalone JS
        malformed_prev = [
            None,
            "bad_item",
            {"game": 1, "c9_picks": None, "opp_picks": ["ksante", None, "skarner"]},
        ]
        st_null = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=malformed_prev,  # type: ignore[arg-type]
            game_number=3,
            c9_side="BLUE",
            draft_actions=[],
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(st_null["game_number"], 3)
        self.assertTrue(all(isinstance(g, dict) for g in st_null["effective_previous_games"]))

        # Blank, boolean, array, and non-finite game_number inputs must preserve previous_games identically
        two_prev = OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"][:2]
        for ignored_gn in ("", "   ", False, True, [], float("inf"), float("nan")):
            st_ign = analyze_fearless_draft(
                opponent_id="tl_lta",
                previous_games=two_prev,
                game_number=ignored_gn,  # type: ignore[arg-type]
                corpus=None,
            )
            self.assertEqual(st_ign["game_number"], 3)
            self.assertEqual(st_ign["c9_locked_count"], 20)

        # Verify 1-for-1 AI Suggestion <-> Bo3/Bo5 Plan sync on EVERY game tab G1..G5 across all snapshot profiles
        for opp_key in ("tl_lta", "fly_lta", "100t_lta"):
            short_hist = OPPONENT_PROFILES[opp_key]["sample_bo5_history"]
            for g_num in range(1, 6):
                st = analyze_fearless_draft(
                    opponent_id=opp_key,
                    previous_games=short_hist,
                    game_number=g_num,
                    c9_side="BLUE",
                    draft_actions=[],
                    series_format="BO5",
                    fearless_mode="HARD",
                    corpus=None,
                )
                self.assertEqual(st["game_number"], g_num)
                self.assertEqual(st["c9_locked_count"], (g_num - 1) * 10)
                self.assertEqual(len(st["effective_previous_games"]), g_num - 1)
                sug_picks = [p["id"] for p in st["live_whole_line"]["lineup"]]
                sug_bans = [b["id"] for b in st["live_whole_line"]["bans"]]
                card = st["series_roadmap"][g_num - 1]
                self.assertEqual(card["status"], "CURRENT")
                self.assertEqual([p["id"] for p in card["picks"]], sug_picks)
                self.assertEqual([b["id"] for b in card["bans"]], sug_bans)

        # Also verify 0-series GRID opponents (e.g. Karmine Corp Blue 48007, Los Ratones 54398) on G1..G5
        corpus = StlGridCorpus()
        if corpus.available:
            for zero_opp in ("48007", "54398", "47363"):
                if zero_opp not in corpus.teams:
                    continue
                for g_num in range(1, 6):
                    st_g = analyze_fearless_draft(
                        opponent_id=zero_opp,
                        previous_games=[],
                        game_number=g_num,
                        c9_side="BLUE",
                        draft_actions=[],
                        series_format="BO5",
                        fearless_mode="HARD",
                        corpus=corpus,
                    )
                    self.assertEqual(st_g["game_number"], g_num)
                    self.assertEqual(st_g["c9_locked_count"], (g_num - 1) * 10)
                    self.assertEqual(
                        [p["id"] for p in st_g["live_whole_line"]["lineup"]],
                        [p["id"] for p in st_g["series_roadmap"][g_num - 1]["picks"]],
                    )

        node_bin = _find_node_binary()
        if node_bin:
            js_path = Path(__file__).resolve().parent.parent / "static" / "standalone_demo.js"
            script = (
                f"const demo = require({json.dumps(str(js_path))});"
                "for (const opp of ['tl_lta', 'fly_lta', '100t_lta']) {"
                "  const hist = demo.handle('/api/series_history?opponent=' + opp).games;"
                "  for (let gn = 1; gn <= 5; gn++) {"
                "    const st = demo.handle('/api/draft/analyze', {body: JSON.stringify({opponent_id: opp, previous_games: [null, ...hist], game_number: gn, series_format: 'BO5', fearless_mode: 'HARD'})});"
                "    if (st.game_number !== gn) throw new Error('bad game_number ' + st.game_number);"
                "    if (st.c9_locked_count !== (gn - 1) * 10) throw new Error('bad locks ' + st.c9_locked_count);"
                "    const sp = st.live_whole_line.lineup.map(x => x.id).join(',');"
                "    const rp = st.series_roadmap[gn - 1].picks.map(x => x.id).join(',');"
                "    if (sp !== rp) throw new Error('desync on ' + opp + ' G' + gn + ': ' + sp + ' vs ' + rp);"
                "  }"
                "}"
                "const twoPrev = demo.handle('/api/series_history?opponent=tl_lta').games.slice(0, 2);"
                "for (const badGn of ['', '   ', false, true, [], {}, 'abc']) {"
                "  const stB = demo.handle('/api/draft/analyze', {body: JSON.stringify({opponent_id:'tl_lta', previous_games: twoPrev, game_number: badGn})});"
                "  const simB = demo.handle('/api/draft/auto_simulate', {body: JSON.stringify({opponent_id:'tl_lta', previous_games: twoPrev, game_number: badGn, scope:'CURRENT'})});"
                "  if (stB.game_number !== 3 || stB.c9_locked_count !== 20 || simB.final_state.game_number !== 3 || simB.completed_history.length !== 3) {"
                "    throw new Error('badGn wiped previous_games: ' + JSON.stringify(badGn));"
                "  }"
                "}"
                "console.log('OK');"
            )
            proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
            self.assertEqual(proc.stdout.strip(), "OK")

    def test_fearless_lock_enforcement_on_soft_to_hard_switch_and_illegal_picks(self):
        g1_hist = [OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"][0]]
        # In G1: C9 picked gnar/vi/ahri/xayah/rakan; Opponent picked ksante/skarner/orianna/varus/rell.
        # In G2 SOFT mode, C9 is allowed to pick Opponent's G1 pick 'ksante', followed by RED picks and C9 B2 pick.
        soft_actions = [
            {"side": "BLUE", "action": "BAN", "champ_id": "kalista"},
            {"side": "RED", "action": "BAN", "champ_id": "rumble"},
            {"side": "BLUE", "action": "BAN", "champ_id": "taliyah"},
            {"side": "RED", "action": "BAN", "champ_id": "jax"},
            {"side": "BLUE", "action": "BAN", "champ_id": "maokai"},
            {"side": "RED", "action": "BAN", "champ_id": "wukong"},
            {"side": "BLUE", "action": "PICK", "champ_id": "ksante"},
            {"side": "RED", "action": "PICK", "champ_id": "sejuani"},
            {"side": "RED", "action": "PICK", "champ_id": "azir"},
            {"side": "BLUE", "action": "PICK", "champ_id": "aurora"},
        ]
        st_soft = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="BLUE",
            draft_actions=soft_actions,
            fearless_mode="SOFT",
            corpus=None,
        )
        self.assertEqual(len(st_soft["valid_draft_actions"]), 10)
        self.assertIn("ksante", [s["champ_id"] for s in st_soft["c9_slots"]])

        # Toggling SOFT -> HARD must reject 'ksante' at B1 AND prevent downstream R1/R2/B2 from shifting onto B1
        st_hard = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="BLUE",
            draft_actions=soft_actions,
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertEqual(len(st_hard["valid_draft_actions"]), 6)
        self.assertEqual(st_hard["turn"]["index"], 6)
        self.assertEqual(st_hard["turn"]["side"], "BLUE")
        self.assertEqual(st_hard["turn"]["action"], "PICK")
        self.assertNotIn("ksante", [s["champ_id"] for s in st_hard["c9_slots"]])

        # Verify auto_simulate(scope="CURRENT") syncs valid_draft_actions (never stalls on Soft->Hard dirty actions)
        # and forwards optional game_number cleanly
        sim_from_dirty_10 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="BLUE",
            draft_actions=soft_actions,
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertTrue(sim_from_dirty_10["final_state"]["turn"]["complete"])
        self.assertEqual(sim_from_dirty_10["total_turns_simulated"], 20)
        self.assertEqual(
            [a["champ_id"] for a in sim_from_dirty_10["matches"][0]["draft_actions"][:6]],
            [a["champ_id"] for a in soft_actions[:6]],
        )
        self.assertNotIn("ksante", sim_from_dirty_10["matches"][0]["history_entry"]["c9_picks"])

        # Even a full 20-turn SOFT action list with 'ksante' at B1 must preserve the 6 valid bans & complete in HARD
        sim_soft_20 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="BLUE",
            draft_actions=soft_actions,
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="SOFT",
            corpus=None,
        )
        self.assertEqual(len(sim_soft_20["matches"][0]["draft_actions"]), 20)
        sim_from_dirty_20 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="BLUE",
            draft_actions=sim_soft_20["matches"][0]["draft_actions"],
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
        )
        self.assertTrue(sim_from_dirty_20["final_state"]["turn"]["complete"])
        self.assertEqual(sim_from_dirty_20["total_turns_simulated"], 20)
        self.assertEqual(
            [a["champ_id"] for a in sim_from_dirty_20["matches"][0]["draft_actions"][:6]],
            [a["champ_id"] for a in soft_actions[:6]],
        )
        self.assertNotIn("ksante", sim_from_dirty_20["matches"][0]["history_entry"]["c9_picks"])

        sim_g4 = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=g1_hist,
            c9_side="RED",
            draft_actions=[],
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="HARD",
            corpus=None,
            game_number=4,
        )
        self.assertEqual(sim_g4["final_state"]["game_number"], 4)
        self.assertEqual(sim_g4["final_state"]["c9_locked_count"], 30)
        self.assertEqual(len(sim_g4["completed_history"]), 4)
        all_g4_picks = [
            cid
            for g in sim_g4["completed_history"]
            for cid in (g["c9_picks"] + g["opp_picks"])
        ]
        self.assertEqual(len(all_g4_picks), 40)
        self.assertEqual(len(set(all_g4_picks)), 40)

        node_bin = _find_node_binary()
        if node_bin:
            js_path = Path(__file__).resolve().parent.parent / "static" / "standalone_demo.js"
            script = (
                f"const demo = require({json.dumps(str(js_path))});"
                f"const payload = {{opponent_id:'tl_lta', previous_games:{json.dumps(g1_hist)}, c9_side:'BLUE', draft_actions:{json.dumps(soft_actions)}, fearless_mode:'HARD'}};"
                "const st = demo.handle('/api/draft/analyze', {body: JSON.stringify(payload)});"
                "const simDirty = demo.handle('/api/draft/auto_simulate', {body: JSON.stringify({...payload, scope:'CURRENT', series_format:'BO5'})});"
                f"const simDirty20 = demo.handle('/api/draft/auto_simulate', {{body: JSON.stringify({{...payload, draft_actions:{json.dumps(sim_soft_20['matches'][0]['draft_actions'])}, scope:'CURRENT', series_format:'BO5'}})}});"
                f"const simG4 = demo.handle('/api/draft/auto_simulate', {{body: JSON.stringify({{opponent_id:'tl_lta', previous_games:{json.dumps(g1_hist)}, c9_side:'RED', draft_actions:[], scope:'CURRENT', series_format:'BO5', fearless_mode:'HARD', game_number:4}})}});"
                "const g4Picks = simG4.completed_history.flatMap(g => g.c9_picks.concat(g.opp_picks));"
                "console.log(JSON.stringify({"
                "  validLen: st.valid_draft_actions.length, turnIdx: st.turn.index, picked: st.c9_slots.map(s => s.champ_id).filter(Boolean),"
                "  dirtyComplete: simDirty.final_state.turn.complete, dirtyTurns: simDirty.total_turns_simulated,"
                "  dirtyFirst6: simDirty.matches[0].draft_actions.slice(0, 6).map(a => a.champ_id),"
                "  dirtyHasKsante: simDirty.matches[0].history_entry.c9_picks.includes('ksante'),"
                "  dirty20Complete: simDirty20.final_state.turn.complete, dirty20First6: simDirty20.matches[0].draft_actions.slice(0, 6).map(a => a.champ_id),"
                "  g4Num: simG4.final_state.game_number, g4Locks: simG4.final_state.c9_locked_count,"
                "  g4HistLen: simG4.completed_history.length, g4UniquePicks: new Set(g4Picks).size"
                "}));"
            )
            proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
            out = json.loads(proc.stdout.strip())
            self.assertEqual(out["validLen"], 6)
            self.assertEqual(out["turnIdx"], 6)
            self.assertEqual(out["picked"], [])
            self.assertTrue(out["dirtyComplete"])
            self.assertEqual(out["dirtyTurns"], 20)
            self.assertEqual(out["dirtyFirst6"], [a["champ_id"] for a in soft_actions[:6]])
            self.assertFalse(out["dirtyHasKsante"])
            self.assertTrue(out["dirty20Complete"])
            self.assertEqual(out["dirty20First6"], [a["champ_id"] for a in soft_actions[:6]])
            self.assertEqual(out["g4Num"], 4)
            self.assertEqual(out["g4Locks"], 30)
            self.assertEqual(out["g4HistLen"], 4)
            self.assertEqual(out["g4UniquePicks"], 40)

    def test_locked_ban_preserves_threat_wr_varied_priors_and_copy_accuracy(self):
        # 1. Varied pro-meta priors & non-alphabetical Game-5 lineups
        for opp_key in ("tl_lta", "fly_lta", "100t_lta"):
            st = analyze_fearless_draft(
                opponent_id=opp_key,
                previous_games=OPPONENT_PROFILES[opp_key]["sample_bo5_history"],
                game_number=5,
                series_format="BO5",
                fearless_mode="HARD",
                corpus=None,
            )
            distinct_wrs = {c["wr_pct"] for c in st["available_champions"]}
            self.assertGreaterEqual(len(distinct_wrs), 6)
            g5_ids = [p["id"] for p in st["series_roadmap"][4]["picks"]]
            self.assertEqual(len(g5_ids), 5)
            self.assertFalse(all(cid.startswith("a") for cid in g5_ids))

        # 2. Locked ban preserves opponent threat WR% (never drops to 52% global fallback)
        st0 = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[],
            series_format="BO5",
            corpus=None,
        )
        first_ban = st0["best_move"]
        self.assertGreater(first_ban["wr_pct"], 60)
        st1 = analyze_fearless_draft(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            draft_actions=[{"side": "BLUE", "action": "BAN", "champ_id": first_ban["id"]}],
            series_format="BO5",
            corpus=None,
        )
        self.assertEqual(st1["live_whole_line"]["bans"][0]["id"], first_ban["id"])
        self.assertEqual(st1["live_whole_line"]["bans"][0]["wr_pct"], first_ban["wr_pct"])
        self.assertEqual(st1["series_roadmap"][0]["bans"][0]["wr_pct"], first_ban["wr_pct"])

        # Also check GRID corpus Naafiri 88% preservation when available
        corpus = StlGridCorpus()
        if corpus.available and "47363" in corpus.teams:
            hist_tl = corpus.get_series_fearless_history("3000374", "47363")[:2]
            st_tl0 = analyze_fearless_draft("47363", hist_tl, c9_side="BLUE", draft_actions=[], corpus=corpus)
            bm_tl = st_tl0["best_move"]
            st_tl1 = analyze_fearless_draft(
                "47363",
                hist_tl,
                c9_side="BLUE",
                draft_actions=[{"side": "BLUE", "action": "BAN", "champ_id": bm_tl["id"]}],
                corpus=corpus,
            )
            self.assertEqual(st_tl1["live_whole_line"]["bans"][0]["wr_pct"], bm_tl["wr_pct"])
            self.assertEqual(st_tl1["series_roadmap"][2]["bans"][0]["wr_pct"], bm_tl["wr_pct"])

        # 3. Copy accuracy: zero "Matches 3–3" / "Matches 5–5", consistent 5 ban pills, and "+5" in SOFT post_summary
        for fmt, total_n in (("BO3", 3), ("BO5", 5)):
            for g_num in range(1, total_n + 1):
                st_copy = analyze_fearless_draft(
                    opponent_id="tl_lta",
                    previous_games=OPPONENT_PROFILES["tl_lta"]["sample_bo5_history"],
                    game_number=g_num,
                    series_format=fmt,
                    corpus=None,
                )
                for card in st_copy["series_roadmap"]:
                    self.assertNotIn("Matches 3–3", card["deny_goal"])
                    self.assertNotIn("Matches 5–5", card["deny_goal"])
                    self.assertEqual(len(card["bans"]), 5)

        soft_sim = auto_simulate_draft_scope(
            opponent_id="tl_lta",
            previous_games=[],
            c9_side="BLUE",
            scope="CURRENT",
            series_format="BO5",
            fearless_mode="SOFT",
            corpus=None,
        )
        self.assertTrue(any("(+5 new Fearless locks)" in line for line in soft_sim["final_state"]["post_summary"]))

        # 4. Exact Python vs standalone_demo.js parity on Recipe 3 "3. PUNISH LOCKED PICK", comp_traits, and WR
        node_bin = _find_node_binary()
        if node_bin:
            js_path = Path(__file__).resolve().parent.parent / "static" / "standalone_demo.js"
            mid_payload = {
                "opponent_id": "fly_lta",
                "previous_games": [],
                "c9_side": "RED",
                "draft_actions": [
                    {"side": "BLUE", "action": "BAN", "champ_id": "gnar"},
                    {"side": "RED", "action": "BAN", "champ_id": "orianna"},
                    {"side": "BLUE", "action": "BAN", "champ_id": "vi"},
                    {"side": "RED", "action": "BAN", "champ_id": "sejuani"},
                    {"side": "BLUE", "action": "BAN", "champ_id": "ahri"},
                    {"side": "RED", "action": "BAN", "champ_id": "xayah"},
                    {"side": "BLUE", "action": "PICK", "champ_id": "renekton"},
                ],
                "series_format": "BO5",
                "fearless_mode": "HARD",
            }
            py_mid = analyze_fearless_draft(**mid_payload, corpus=None)
            self.assertEqual(py_mid["denial_playbook"][2]["tag"], "3. PUNISH LOCKED PICK")
            script = (
                f"const demo = require({json.dumps(str(js_path))});"
                f"console.log(JSON.stringify(demo.handle('/api/draft/analyze', {{body: JSON.stringify({json.dumps(mid_payload)})}})));"
            )
            proc = subprocess.run([node_bin, "-e", script], capture_output=True, text=True, check=True)
            js_mid = json.loads(proc.stdout.strip())
            self.assertEqual(py_mid["projected_c9_wr"], js_mid["projected_c9_wr"])
            self.assertEqual(py_mid["denial_playbook"], js_mid["denial_playbook"])
            self.assertEqual(py_mid["live_whole_line"], js_mid["live_whole_line"])
            self.assertEqual(py_mid["series_roadmap"], js_mid["series_roadmap"])

    def test_zstd_warning_fallback_and_zero_false_turn0_pool_pinches(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "meta").mkdir()
            (tmp_path / "lol").mkdir()
            (tmp_path / "meta" / "games.csv").write_text("series_id,game_id\n", encoding="utf-8")
            (tmp_path / "lol" / "series.csv").write_text("series_id,file\n", encoding="utf-8")

            err_buf = io.StringIO()
            with patch.object(stl_loader_mod, "_zstd", None):
                with redirect_stderr(err_buf):
                    fallback_corpus = StlGridCorpus(data_dir=tmp_path)
            self.assertFalse(fallback_corpus.available)
            self.assertIn("pip install zstandard", err_buf.getvalue())

        corpus = StlGridCorpus()
        if corpus.available:
            for opp in corpus.list_selectable_opponents():
                st = analyze_fearless_draft(
                    opponent_id=opp["id"],
                    previous_games=[],
                    c9_side="BLUE",
                    draft_actions=[],
                    corpus=corpus,
                )
                self.assertEqual(
                    len(st["pinch_alerts"]),
                    0,
                    f"Unexpected Turn-0 pinch alert on {opp['raw_name']}: {st['pinch_alerts']}",
                )
                for slot in st["opp_slots"]:
                    self.assertGreaterEqual(
                        slot["remaining_sa"],
                        3,
                        f"Low-sample false Turn-0 pinch on {opp['raw_name']} {slot['role']}",
                    )
                self.assertFalse(
                    any("Already Starved" in dp["title"] for dp in st["denial_playbook"]),
                    f"False Turn-0 'Already Starved!' on {opp['raw_name']}",
                )

    def test_repo_hygiene_no_personal_paths_or_brittle_sdk_lock(self):
        repo_root = Path(__file__).resolve().parent.parent
        personal_prefix = "/" + "Users" + "/"
        checked_files = [
            repo_root / "README.md",
            repo_root / "AI_SHOWCASE.md",
            repo_root / "docs" / "DEVPOST_SUBMISSION.md",
            repo_root / "tests" / "test_riftbrief.py",
            repo_root / "static" / "index.html",
            repo_root / "static" / "standalone_demo.js",
            repo_root / ".idea" / "misc.xml",
        ]
        for fpath in checked_files:
            content = fpath.read_text(encoding="utf-8")
            self.assertNotIn(personal_prefix, content, f"Personal path leaked in {fpath.name}")
        misc_xml = (repo_root / ".idea" / "misc.xml").read_text(encoding="utf-8")
        self.assertNotIn('project-jdk-name="Python 3.14"', misc_xml)

        index_html = (repo_root / "static" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("pauseAutoAiOnce", index_html)
        inline_switch_start = index_html.index(".inline-switch {")
        inline_switch_block = index_html[inline_switch_start : index_html.index("}", inline_switch_start)]
        self.assertIn("min-height: 36px;", inline_switch_block)


if __name__ == "__main__":
    unittest.main()
