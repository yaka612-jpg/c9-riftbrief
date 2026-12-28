# Cloud9 RiftBrief — Tablet-Ready Fearless Draft Organizer (Blueprint B)

Visual **Bo3 & Bo5 Fearless Draft Organizer** in Cloud9 Blue & White for **Cloud9 Kia** League of Legends coaching staff. Powered by **728 official 2025–2026 GRID LoL pro series** (`142 Cloud9 Kia games`, `155 HD champion portraits`).

## What It Solves
- **Tracks Hard & Soft Fearless Lockouts**: locks previously played champions automatically (`10/game` in Hard Fearless, `5/team/game` in Soft Fearless).
- **Single Decisive Best Move**: recommends the #1 highest win-rate pick or ban for the current turn.
- **Live AI Suggestion + Bo3/Bo5 Sync**: updates the full 5-pick & 5-ban plan for the current match after every pick/ban, and syncs Fearless lockouts directly into the Bo3 / Bo5 series plan.
- **Blocks Opponent Comfort Pools**: flags 1-ban role pinches (`POOL PINCH: 1 LEFT`) and `STEAL` picks that save bans.

## Core Views
- **Best Move**: 1 decisive hero card for the current turn + automatic Opponent AI replies.
- **AI Suggestion**: live current-match 5-role lineup & 5-ban recommendation synced directly with the Bo3 / Bo5 Plan.
- **Win-Rate & Deny**: top opponent threats to ban, priority Cloud9 picks, and 3 denial recipes.
- **Bo3 / Bo5 Plan**: non-overlapping 3-game and 5-game series roadmaps synced live with the current match.
- **Guide**: built-in plain-English reference modal for Hard/Soft Fearless rules and stage controls.

## Quick Start
1. Clone the official hackathon dataset **next to** (never inside) this repository:
   ```bash
   git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git ../stl-hackathon-2026-grid-starter
   cd ../stl-hackathon-2026-grid-starter && git sparse-checkout set meta lol
   ```
   *(Falls back automatically to a built-in 155-champion snapshot if `STL_DATA_DIR` is absent.)*
2. Run unit tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
3. Launch the Draft Organizer:
   ```bash
   python3 server.py --port 8788
   ```
   Open `http://127.0.0.1:8788`.

## JetBrains Tooling & License
- Includes `.idea/` run configuration and `.junie/guidelines.md` (see `AI_SHOWCASE.md`).
- MIT License (`LICENSE`). Official GRID match files remain external under `STL_DATA_DIR` and are never committed.
