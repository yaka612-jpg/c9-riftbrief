# RiftBrief — Cloud9 Kia LoL Macro Scout & Bo5 Fearless Draft

1-page war room for **Cloud9 Kia** League of Legends coaches. Streams the official 745-series **Sky's The Limit 2026 GRID LoL** `.jsonl.zst` corpus in memory and turns raw telemetry into short, stage-ready bullet points.

## What It Solves
- **Replaces 12-tab spreadsheets on stage**: coaches only get 30 seconds per pick/ban.
- **Built for Bo5 Fearless Draft**: locks up to 40 played champions across Games 1–5 automatically.
- **Real Player-Pool Pinch Radar**: flags when 1 ban leaves an opponent starter with zero S/A comfort picks.
- **Never loses scrim progress**: auto-saves series state to URL + local storage and prints a 1-page stage card.

## Core Features
- **4-Bullet Opponent Macro & Draft Brief**: streams `.jsonl.zst` feeds (`slayVoidGrub`, `slayDragon`, `slayRiftHerald`, `slayBaron`, turret plates, `draftActions`) across 728 valid 2025–2026 pro series (`142 Cloud9 Kia games`).
- **1-Click Real Series Replay**: step through real 2026 LCS Bo3/Bo5 series (e.g., `Team Liquid Alienware vs Cloud9 Kia`, `LYON vs Cloud9 Kia` on Patch 16.17) game by game.
- **Next 3 Bans & Next 4 Cloud9 Kia Picks**: role-aware comfort (`Thanatos`, `Blaber`, `Loki`, `Tactical`, `Vulcan`), counter/synergy, and frontline/AP balance in 1-line bullets.
- **30-Second Stage Clock + 1-Click Print Card**: drill real draft pressure or print an A4 clipboard sheet between Bo5 games.
- **Zero Dependencies**: runs out of the box on Python 3.14 standard library (`compression.zstd`).

## Quick Start
1. Clone the official hackathon data repo **next to** (never inside) this repository:
   ```bash
   git clone --filter=blob:none --sparse https://github.com/cloud9esports/stl-hackathon-2026-grid-starter.git ../stl-hackathon-2026-grid-starter
   cd ../stl-hackathon-2026-grid-starter && git sparse-checkout set meta lol
   ```
   *(If `STL_DATA_DIR` is absent, RiftBrief automatically falls back to a built-in snapshot so judges can still preview the UI.)*
2. Run automated tests:
   ```bash
   python3 -m unittest discover -s tests -v
   ```
3. Launch the Coach War Room:
   ```bash
   python3 server.py --port 8788
   ```
   Open `http://127.0.0.1:8788`.

## JetBrains Tooling
- Configured with `.idea/` run configurations for **PyCharm / IntelliJ IDEA** and `.junie/guidelines.md` for **JetBrains Junie**.
- See `AI_SHOWCASE.md` for our AI-powered development workflow.

## License
- Code licensed under MIT (`LICENSE`). Official GRID match data remains external under `STL_DATA_DIR` and is never committed or redistributed.
