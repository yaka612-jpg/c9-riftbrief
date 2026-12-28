#!/usr/bin/env python3
"""Zero-dependency HTTP server for RiftBrief (Cloud9 LoL Macro & Fearless Draft)."""

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from engine.fearless_engine import analyze_fearless_draft, build_macro_scouting_brief
from engine.grid_client import GridClient
from engine.pro_dataset import CHAMPIONS, OPPONENT_PROFILES

ROOT_DIR = Path(__file__).resolve().parent
STATIC_DIR = ROOT_DIR / "static"
GRID = GridClient()


class RiftBriefHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/status":
            self._send_json(
                {
                    "app": "RiftBrief",
                    "grid": GRID.status(),
                    "opponents": [
                        {
                            "id": p["id"],
                            "name": p["name"],
                            "matches_analyzed": p["matches_analyzed"],
                            "sample_bo5_history": p["sample_bo5_history"],
                        }
                        for p in OPPONENT_PROFILES.values()
                    ],
                    "champion_count": len(CHAMPIONS),
                }
            )
            return

        if path == "/api/scouting":
            opp_id = (qs.get("opponent") or ["tl_lta"])[0]
            self._send_json(build_macro_scouting_brief(opp_id))
            return

        if path == "/api/grid/series":
            self._send_json(GRID.fetch_recent_lol_series(limit=5))
            return

        # Serve static UI
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if not str(target).startswith(str(STATIC_DIR)) or not target.is_file():
            self._send_json({"error": "Not found"}, status=404)
            return

        ctype, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        body = self._read_json_body()

        if parsed.path == "/api/grid/key":
            GRID.set_runtime_key(
                api_key=str(body.get("api_key", "")),
                tier=str(body.get("tier", "open")),
            )
            self._send_json({"ok": True, "grid": GRID.status()})
            return

        if parsed.path == "/api/draft/analyze":
            opp_id = str(body.get("opponent_id", "tl_lta"))
            previous_games = body.get("previous_games") or []
            current_bans = body.get("current_bans") or []
            c9_picks = body.get("c9_picks") or []
            opp_picks = body.get("opp_picks") or []
            c9_side = str(body.get("c9_side", "BLUE"))
            result = analyze_fearless_draft(
                opponent_id=opp_id,
                previous_games=previous_games,
                current_bans=current_bans,
                c9_picks=c9_picks,
                opp_picks=opp_picks,
                c9_side=c9_side,
            )
            self._send_json(result)
            return

        self._send_json({"error": "Not found"}, status=404)

    def log_message(self, fmt: str, *args) -> None:
        return


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RiftBrief server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8788)
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), RiftBriefHandler)
    print(f"RiftBrief running on http://{args.host}:{args.port}")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
