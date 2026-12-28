# Cloud9 RiftBrief — Tablet-Ready Fearless Draft Organizer (Blueprint B)

Visual **Bo3 & Bo5 Fearless Draft Organizer** in Cloud9 Blue & White for **Cloud9 Kia** League of Legends coaching staff. Powered by **728 official 2025–2026 GRID LoL pro series** (`142 Cloud9 Kia games`, `155 HD champion portraits`).

## What It Solves
- **Tracks Hard & Soft Fearless Lockouts**: locks previously played champions automatically (`10/game` in Hard Fearless, `5/team/game` in Soft Fearless).
- **Highest Win-Rate Picks & Bans First**: ranks every legal move by smoothed GRID pro win rate and player comfort.
- **Blocks Opponent Comfort Pools**: flags 1-ban role pinches (`Pool: 1 Left!`) and `Steal` picks that save bans.
- **1-Tap AI Full Auto**: simulates the **Current Match** (`20` turns), a full **Bo3** (`60` turns), or a full **Bo5** (`100` turns) live or instantly.

## Core Views
- **1. Best Move Now**: 3 large 1-tap recommendation cards + automatic Opponent AI replies.
- **2. AI Full Auto**: 1-tap automated simulation for **Current Match**, **Full Bo3**, and **Full Bo5** (`Live` or `Instant`).
- **3. Win-Rate & Block**: top opponent threats to ban, priority Cloud9 picks, and 3 denial recipes.
- **4. Bo3 / Bo5 Plan**: non-overlapping 3-game and 5-game pick/ban roadmaps.
- **? Guide**: built-in plain-English reference modal for Hard/Soft Fearless rules and tablet touch controls.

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
