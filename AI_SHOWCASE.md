# AI-Powered Workflow Story — Building Cloud9 RiftBrief

How JetBrains tooling and AI coding agents helped us turn 728 pro League of Legends series into a fast, stage-ready Fearless Draft Organizer for Cloud9 Kia coaches.

## JetBrains Tools & Agent Setup

- **JetBrains IDE Configurations (`.idea/`)**: Standardized 1-click run configurations for `RiftBrief Server` (`server.py --port 8788`) and `RiftBrief Unit Tests` (`tests/test_riftbrief.py`) so every iteration followed a tight edit-run-verify loop.
- **Junie Project Guidelines (`.junie/guidelines.md`)**: Gave AI coding agents explicit project rules up front — keep all statistical calculations inside `engine/`, keep every UI card in short plain-English bullets, and never commit proprietary GRID files.
- **JetBrains Air CLI (`v3.3.0`) & `.air/cloud/startup.sh`**: Configured repository bootstrap checks that verify Python 3, scan `git ls-files` to block accidental GRID dataset leaks, and run all unit tests automatically.

## How We Split Work Between Human & AI Agents

- **Human Product & Coaching Direction**: Defined the real stage workflow for Cloud9 coaches — Cloud9 Sky Blue (`#00AEEF`) and Pure White (`#FFFFFF`) accents on a dark tactical stage HUD, `Hide Locked` ON by default, top-right `Hard / Soft Fearless` switch, 1 single decisive `Best Move` card, and live sync between `AI Suggestion` and the `Bo3 / Bo5 Plan`.
- **AI Agent Backend Engineering**: Built the zero-dependency Python 3.14 in-memory `.jsonl.zst` streamer (`engine/stl_loader.py`, with `zstandard` fallback on Python `<= 3.13`), the 20-turn pro draft state machine (`engine/fearless_engine.py`), and the non-overlapping Bo3/Bo5 series planner.
- **AI Agent Test & Edge-Case Auditing**: Wrote 19 deterministic unit tests (`tests/test_riftbrief.py`) covering Hard vs Soft Fearless lock counts, Soft-to-Hard mid-draft lock enforcement, unplayed `G1–G5` tab sync, mid-draft `Undo` in Auto-AI mode, stolen/banned pick re-planning, 5-game step-by-step `Best Move` + `AI Suggestion` invariants, and 100-turn Bo5 full-series integrity.

## Real Bugs Caught & Fixed Through Our AI + Test Loop

- **Undo vs Auto-Opponent AI Race**: Early manual testing showed that clicking `Undo` when Opponent AI was set to `Auto` immediately re-triggered the AI move; we added clean turn-rewind logic so `Undo` steps back to Cloud9's previous decision reliably.
- **Mid-Draft Series Desync**: When an opponent banned or stole a planned pick in Game 1, static series plans became stale; we linked `AI Suggestion` and `Bo3 / Bo5 Plan` in one pass so banning a planned champion updates both the active match and Games 2–5 with zero duplicate picks.
- **Zero-Redistribution Judge Demo**: Because the official GRID `.jsonl.zst` corpus cannot be redistributed in git, we paired the local in-memory `STL_DATA_DIR` loader with a clean standalone browser snapshot (`static/standalone_demo.js`) so judges can test instantly on GitHub Pages or locally with full GRID data.

## Key Takeaway

- Clear agent guardrails (`.junie/guidelines.md` + `.air/cloud/startup.sh`) plus fast unit tests let us spend human time on real coaching clarity instead of boilerplate — shipping a zero-clutter draft clipboard coaches can read in one glance.
