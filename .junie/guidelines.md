# Junie Project Guidelines — Cloud9 RiftBrief

## Architecture Rules

- Keep all win-rate estimation, comfort-pool pinch scoring, and Bo3/Bo5 Fearless Draft calculations inside `engine/`.
- Keep `static/index.html` zero-build, tablet-friendly, and styled in Cloud9 Sky Blue (`#00AEEF`) and Pure White (`#FFFFFF`) with zero emojis.
- Route all optional live GRID GraphQL calls through `engine/grid_client.py` so `GRID_API_KEY` stays strictly server-side.

## Hackathon Data License Guardrails

- Never commit, stage, or copy any file from `stl-hackathon-2026-grid-starter` (`.zst`, `.jsonl`, `.csv`, `.parquet`, `.sqlite`, `.duckdb`, or `meta/`).
- Load official match feeds strictly in memory from `STL_DATA_DIR` (default `../stl-hackathon-2026-grid-starter`).
- Keep `engine/pro_dataset.py` and `static/standalone_demo.js` clean of proprietary GRID match extracts so the fallback and GitHub Pages demo remain redistributable.

## Fearless Draft Domain Rules

- Follow the official 20-turn pro League of Legends draft sequence (6 Phase-1 bans, 6 Phase-1 picks, 4 Phase-2 bans, 4 Phase-2 picks).
- Lock 10 champions per completed game in Hard Fearless mode, or 5 champions per team per completed game in Soft Fearless mode.
- Keep `Best Move` focused on 1 single top recommendation card, and keep `AI Suggestion` synced live with the current game inside `Bo3 / Bo5 Plan`.

## Verification Before Commit

- Run `python3 -m unittest discover -s tests -v` after every backend or standalone demo change.
- Run `git ls-files | grep -Ei '\.(zst|jsonl|csv|parquet|sqlite|duckdb)$|stl-hackathon-2026-grid-starter'` and confirm empty output before every commit.
