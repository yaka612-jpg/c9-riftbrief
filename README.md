# RiftBrief — Cloud9 LoL Macro Scout & Bo5 Fearless Draft

1-page war room for League of Legends coaches. Keeps all data crunching in the backend and shows short, stage-ready bullet points.

## What It Solves
- **No more 12-tab spreadsheets on stage**: coaches only have 30 seconds per pick/ban.
- **Built for Bo5 Fearless Draft**: tracks up to 40 locked champions across Games 1–5 automatically.
- **Spots champion-pool pinches instantly**: warns when 1 ban leaves an opponent player with zero comfort picks.

## Core Features
- **4-Bullet Opponent Macro Brief**: summarizes Voidgrubs vs Drake habits, Atakhan fights, Blue/Red bias, and Game 4–5 stamina from GRID match data.
- **Fearless Role Pinch Radar**: flags exact opponent roles one ban away from dropping out of S/A comfort picks.
- **Next 3 Bans & Next 4 Picks**: plain-English bullet recommendations for Cloud9's current draft state.
- **Live GRID GraphQL + Zero-Setup Snapshot**: connects to `api-op.grid.gg` / `api.grid.gg` via server-side `x-api-key`, with built-in LTA Bo5 series data ready out of the box.
- **1-Click Print Stage Card**: prints a clean 1-page clipboard sheet between Bo5 games.

## Quick Start
- Run automated tests:
  ```bash
  python3 -m unittest discover -s tests -v
  ```
- Start local server:
  ```bash
  python3 server.py --port 8788
  ```
- Open `http://127.0.0.1:8788` in any browser (optional: set `GRID_API_KEY` env var or paste key in the UI drawer).

## JetBrains Tooling
- Configured with `.idea/` run configurations for **PyCharm / IntelliJ IDEA** and `.junie/guidelines.md` for **JetBrains Junie**.
- See `AI_SHOWCASE.md` for our AI-powered build workflow.

## License
- MIT (`LICENSE`)
