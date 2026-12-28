# Cloud9 RiftBrief — Fearless Draft Organizer (Blueprint B)

Visual **Bo3 & Bo5 Fearless Draft Organizer** built in Cloud9's Blue & White palette for **Cloud9 Kia** League of Legends coaching staff. Powered by **728 official 2025–2026 GRID LoL pro series** (`142 Cloud9 Kia games`, `155 HD champion portraits`).

## What It Solves
- **Tracks Bo3 & Bo5 Fearless Lockouts Automatically**: once a champion is played, neither team can pick it again for the rest of the series (`🔒 G1` .. `🔒 G4`).
- **Highest Win-Rate Picks & Bans First**: ranks every legal move by smoothed GRID pro win rate + player comfort.
- **Blocks Opponent Comfort Pools**: highlights 1-ban role pinches (`Pool: 1 Left!`) and `Steal` picks that save bans.
- **Non-Overlapping 3-Game (Bo3) & 5-Game (Bo5) Plans**: maps out complete multi-game pick/ban allocations with zero duplicate champions.

## Core Views
- **1. Best Pick / Ban Now**: 3 large 1-click recommendation cards + automatic Opponent AI replies.
- **2. Highest Win-Rate & Block Opponent**: top win-rate threats, priority Cloud9 picks, and 3 ways to starve opponent comfort pools.
- **3. Multi-Game Plan (Bo3 / Bo5)**: side-by-side Game 1–3 or Game 1–5 pick/ban allocations.
- **📖 Built-In Reference Guide**: plain-English explanation of Fearless Draft rules, pool pinches, and badge meanings right at the bottom of the screen.

## Quick Start
1. Clone the official hackathon dataset **next to** (never inside) this repository:
   ```bash
   git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git ../stl-hackathon-2026-grid-starter
   cd ../stl-hackathon-2026-grid-starter && git sparse-checkout set meta lol
   ```
   *(Falls back automatically to a built-in snapshot if `STL_DATA_DIR` is not present.)*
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
