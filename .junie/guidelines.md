# Junie Guidelines — RiftBrief (Cloud9 LoL Coach War Room)

- Keep every UI card, API summary, and README section in short, plain-English bullet points.
- Keep all win-rate scoring, pinch scoring, and Bo5 Fearless Draft calculations inside `engine/`.
- Never expose `GRID_API_KEY` to client-side JavaScript; route all GRID GraphQL calls through `engine/grid_client.py`.
- Run `python3 -m unittest discover -s tests` after every backend change.
