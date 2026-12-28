# AI-Powered Workflow Story — Building RiftBrief

How AI coding agents and JetBrains tooling helped turn pro League of Legends match telemetry into a 1-page coach clipboard.

## What We Used
- **JetBrains IDE & `.junie/guidelines.md`**: enforced strict separation between backend statistical scoring (`engine/`) and bullet-only coach UI (`static/index.html`).
- **Automated Test Loop (`tests/test_riftbrief.py`)**: every Bo5 Fearless lock-out rule and role-pinch edge case was verified with instant unit tests before touching the UI.

## Key Problems Solved with AI Assistance
- **Normalizing GRID GraphQL & Offline Snapshots**: mapped live `allSeries` / match telemetry and local LTA Bo5 history into one shared schema so judges can test with zero API setup.
- **Game 4–5 Fearless Pinch Detection**: simulated 30+ locked champions across Bo5 series to catch exact 1-ban comfort pool collapses (e.g., exhausting an opponent Top laner's last S/A pick).
- **Zero-Clutter Stage UX**: stripped all formulas from the screen so every recommendation reads like a real assistant coach speaking in one sentence.
