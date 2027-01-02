# Cloud9 RiftBrief — Fearless Draft Organizer

Tablet-ready **Bo3 & Bo5 Fearless Draft Organizer** styled with **Cloud9 Sky Blue (`#00AEEF`) and Pure White (`#FFFFFF`) accents on a dark tactical stage HUD** for **Cloud9 Kia** League of Legends coaches.

Built for **Cloud9 x JetBrains: Sky's The Limit Hackathon** (Category 2: League of Legends — Blueprint B: Modular Draft Organizer supporting Fearless Draft rules).

## What It Does

- Tracks **Hard Fearless** (`10` champions locked per game) and **Soft Fearless** (`5` champions locked per team per game) automatically across Bo3 and Bo5 series.
- Streams **728 valid 2025–2026 GRID LoL pro series** (`142` Cloud9 Kia games, `155` champions) directly in memory from `STL_DATA_DIR`.
- Shows **1 single Best Move card** for the active draft turn so coaches can decide in seconds on stage.
- Updates **AI Suggestion** (current match's recommended `5` picks and `5` bans) after every pick or ban, and syncs live with the **Bo3 / Bo5 Plan**.

## What Problem It Solves

- **Deep-series champion tracking**: By Game 4 or Game 5 of a Fearless series, `30` to `40` champions are locked out and paper notes break down under a 30-second draft clock.
- **Hidden comfort-pool pinches**: Spots when an opponent starter is down to `1` high-win-rate comfort pick (`POOL PINCH: 1 LEFT`) so Cloud9 can ban or steal it.
- **Wasted early picks**: Rationing picks across Games 1–5 prevents Cloud9 from burning key carry champions too early in the series.

## Core Views

- **Best Move**: 1 decisive pick or ban card for the current turn, paired with automatic Opponent AI replies and 1-tap `Undo`.
- **AI Suggestion**: Live 5-role lineup and 5-ban plan for the active match, synced directly with the Bo3 / Bo5 Plan.
- **Win-Rate & Deny**: Highest-win-rate opponent threats, Cloud9 comfort picks, 3 plain-English denial plays, and live opponent macro scouting from `/api/scouting`.
- **Bo3 / Bo5 Plan**: Non-overlapping 3-game and 5-game series roadmaps that carry Fearless locks forward automatically.
- **Champion Pool & Guide**: 155 HD champion portraits with `Hide Locked` ON by default, role tabs, instant search, touch-safe `Lock In` preview bar, and a built-in Fearless rules guide.

## Live Judge Web Demo (Zero Setup)

- **Instant Browser Demo**: `https://yaka612-jpg.github.io/c9-riftbrief/`
- Runs an open-source standalone demo snapshot directly in any desktop or tablet browser with zero proprietary GRID files redistributed.

## Screenshots

### Desktop Stage HUD (Best Move + 155 HD Champions)
![Cloud9 RiftBrief Desktop HUD](./docs/screenshots/01_desktop_best_move.png)

### iPad Landscape 3-Column Coach Layout (`1024×768`)
![Cloud9 RiftBrief iPad Landscape](./docs/screenshots/02_ipad_landscape_3col.png)

### iPad Portrait Coach-First Layout (`768×1024`)
![Cloud9 RiftBrief iPad Portrait](./docs/screenshots/03_ipad_portrait_coach_top.png)

## Local Quick Start (Full 728-Series GRID Dataset)

- **1. Clone the official hackathon dataset next to (never inside) this repo**:
  ```bash
  git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git ../stl-hackathon-2026-grid-starter
  cd ../stl-hackathon-2026-grid-starter && git sparse-checkout set meta lol
  ```

- **2. Python runtime (`3.14+` zero-dependency, or `<= 3.13` with `zstandard`)**:
  Python `3.14+` streams `.jsonl.zst` feeds with zero external packages via built-in `compression.zstd`. On Python `<= 3.13`, install `zstandard` first:
  ```bash
  pip install zstandard
  ```

- **3. Run the automated unit test suite (`19/19` tests)**:
  ```bash
  python3 -m unittest discover -s tests -v
  ```

- **4. Start the local server**:
  ```bash
  python3 server.py --port 8788
  ```
  Open `http://127.0.0.1:8788` (if `STL_DATA_DIR` is absent, the server falls back automatically to a clean built-in pro snapshot).

## JetBrains Tooling & AI Workflow

- **JetBrains IDE (`.idea/`)**: Shared Python module configuration plus 1-click run configurations for `RiftBrief Server` and `RiftBrief Unit Tests`.
- **Junie Guidelines (`.junie/guidelines.md`)**: Enforces backend/UI separation, plain-English coach copy, and strict GRID dataset license guardrails.
- **JetBrains Air (`.air/cloud/startup.sh` & Air CLI `v3.3.0`)**: Automates environment verification, zero-data-leak checks, and unit test execution before agent tasks.
- **Workflow Story**: Read [`AI_SHOWCASE.md`](./AI_SHOWCASE.md) for our complete human + AI agent workflow.

## Data Privacy & Open-Source License

- Source code is licensed under the **MIT License** ([`LICENSE`](./LICENSE)).
- Official GRID `.jsonl.zst` feeds and `meta/*.csv` tables remain strictly outside this repository under `STL_DATA_DIR` and are never committed or redistributed.
