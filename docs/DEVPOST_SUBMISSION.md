# Devpost & YouTube Submission Copy — Cloud9 RiftBrief

Ready-to-paste plain-English copy for **Cloud9 x JetBrains: Sky's The Limit Hackathon** (`https://cloud9.devpost.com/`).

## Quick Links & Metadata

- **Project Name**: `Cloud9 RiftBrief`
- **Elevator Pitch (Tagline)**: `Tablet-ready Bo3 & Bo5 Fearless Draft Organizer with Cloud9 Sky Blue (#00AEEF) and Pure White (#FFFFFF) accents on a dark tactical stage HUD — 1 decisive Best Move card, live AI Suggestion synced with series plans, and 728 official GRID pro series.`
- **Category**: `Category 2: League of Legends — Blueprint B: Modular Draft Organizer (Fearless Draft)`
- **Bonus Prize**: `Best AI-Powered Workflow Story ($1,000)`
- **AI Workflow Story URL (`AI_SHOWCASE.md`)**: `https://github.com/yaka612-jpg/c9-riftbrief/blob/main/AI_SHOWCASE.md`
- **Public GitHub Repository**: `https://github.com/yaka612-jpg/c9-riftbrief`
- **Live Judge Web Demo (Zero Setup, Zero GRID Data Redistributed)**: `https://yaka612-jpg.github.io/c9-riftbrief/`
- **Local Demo Video File (`1m 47s`, `1920x1080` MP4)**: `demo/Cloud9_RiftBrief_Demo.mp4`
- **Built With**: `python`, `jetbrains-ide`, `junie`, `jetbrains-air`, `grid-esports-data`, `html5`, `javascript`, `github-pages`

---

## YouTube Title & Description (Paste When Uploading `Cloud9_RiftBrief_Demo.mp4`)

### YouTube Title

`Cloud9 RiftBrief — Tablet-Ready LoL Fearless Draft Organizer (Cloud9 x JetBrains Hackathon)`

### YouTube Description

```text
Cloud9 RiftBrief is a tablet-ready Bo3 & Bo5 Fearless Draft Organizer built for Cloud9 Kia League of Legends coaches in the Cloud9 x JetBrains: Sky's The Limit Hackathon (Category 2 — Blueprint B).

What It Does:
- Tracks Hard Fearless (10 locked per game) and Soft Fearless (5 locked per team per game) automatically across Bo3 and Bo5 series.
- Streams 728 official 2025–2026 GRID LoL pro series (142 Cloud9 Kia games, 155 champions) directly in memory without redistributing proprietary match files.
- Shows 1 single Best Move recommendation card per turn with automatic Opponent AI replies and clean 1-tap Undo.
- Keeps AI Suggestion (current match 5 picks & 5 bans) synced live with the non-overlapping Bo3 / Bo5 Series Plan.

Try It Out:
- Live Web Demo: https://yaka612-jpg.github.io/c9-riftbrief/
- Public GitHub Repo: https://github.com/yaka612-jpg/c9-riftbrief
- JetBrains & AI Workflow Story: https://github.com/yaka612-jpg/c9-riftbrief/blob/main/AI_SHOWCASE.md
```

---

## Devpost Project Story (Paste Into Devpost Description)

```markdown
## Inspiration

- In Fearless Draft series, previously played champions stay locked for the rest of the Bo3 or Bo5.
- By Game 4 or Game 5, 30 to 40 champions are off the board and paper notes break down under a 30-second stage clock.
- We built **Cloud9 RiftBrief** to give Cloud9 Kia coaches a fast, zero-clutter tablet clipboard with Cloud9 Sky Blue (`#00AEEF`) and Pure White (`#FFFFFF`) accents on a dark tactical stage HUD.

## What It Does

- **Tracks Hard & Soft Fearless Lockouts**: Locks 10 champions per game in Hard Fearless or 5 per team per game in Soft Fearless with a single top-right switch.
- **Streams 728 Official GRID Pro Series**: Indexes 142 Cloud9 Kia games and 43 pro opponents across LCS, LTA, LCK, and LEC directly in memory from `STL_DATA_DIR`.
- **Single-Card Best Move**: Recommends 1 clear top pick or ban for the active turn, paired with automatic Opponent AI replies and clean 1-tap `Undo`.
- **Live AI Suggestion + Bo3/Bo5 Plan Sync**: Updates Cloud9's recommended 5 picks and 5 bans after every turn and syncs live with a non-overlapping 3-game or 5-game series plan.
- **Win-Rate & Deny Playbook + Macro Scouting**: Flags 1-ban opponent comfort pinches (`POOL PINCH: 1 LEFT`), `STEAL` picks that deny opponents without spending a ban, and real river/objective tendencies from `/api/scouting`.

## How We Built It

- **Backend (`server.py` & `engine/`)**: Built a zero-dependency Python 3.14 HTTP server that streams `.jsonl.zst` GRID feeds directly via `compression.zstd` (with `pip install zstandard` fallback on Python `<= 3.13`) and writes zero derived files to disk.
- **Stage Tablet UI (`static/index.html`)**: Designed an asymmetric Blue-vs-Red tactical arena with `Hide Locked` ON by default, role filters, instant search, and a touch-safe `Lock In` confirm bar.
- **License-Safe Live Web Demo (`static/standalone_demo.js`)**: Added an open-source standalone browser fallback so judges can test instantly on GitHub Pages with zero proprietary GRID data redistributed.
- **JetBrains Tooling (`.idea/`, `.junie/guidelines.md`, `.air/cloud/startup.sh`)**: Used JetBrains IDE run/test configurations, Junie project rules, JetBrains Air startup checks, and 19 automated unit tests to keep every iteration fast and verified.

## Challenges We Ran Into

- **Undo vs Auto-Opponent AI Timing**: Rewinding a turn while Opponent AI was active originally re-triggered the AI reply; we solved this with turn-aware rewind logic back to Cloud9's previous decision.
- **Keeping Series Plans Synced Mid-Draft**: When an opponent banned or stole a planned pick in Game 1, static Bo5 roadmaps became outdated; we unified `AI Suggestion` and `Bo3 / Bo5 Plan` so live picks and bans carry forward with zero duplicates.
- **Strict GRID Data License Compliance**: To let judges click a live link without ever uploading licensed GRID data, we separated the local `STL_DATA_DIR` streamer from a clean synthetic browser snapshot and enforced automated `git ls-files` leak checks in `.air/cloud/startup.sh`.

## Accomplishments That We're Proud Of

- Zero-clutter stage UX where every recommendation reads like a real assistant coach speaking in one short sentence.
- Full 100-turn Hard Fearless Bo5 simulation verified across 50 unique champions with 19/19 passing unit tests.
- Instant 1-click browser demo on GitHub Pages plus zero-dependency local execution on the full 728-series GRID dataset.

## What We Learned

- Giving AI coding agents clear project boundaries in `.junie/guidelines.md` and automated verification in `.air/cloud/startup.sh` prevents scope creep and license mistakes before they happen.
- Coaches under draft-clock pressure value one decisive move backed by plain-English context far more than raw mathematical formulas on screen.

## What's Next for Cloud9 RiftBrief

- Add optional voice callouts and scrim draft import templates for multi-coach tablet sync during live playoff preparation.
```
