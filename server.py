#!/usr/bin/env python3
"""Zero-dependency HTTP server for RiftBrief (Cloud9 Kia LoL Macro & Fearless Draft)."""

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

from engine.fearless_engine import (
    analyze_fearless_draft,
    auto_simulate_draft_scope,
    build_macro_scouting_brief,
)
from engine.grid_client import GridClient
from engine.pro_dataset import CHAMPIONS, OPPONENT_PROFILES
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus

ROOT_DIR = Path(__file__).resolve().parent
STATIC_DIR = ROOT_DIR / "static"
GRID = GridClient()
CORPUS = StlGridCorpus()


class RiftBriefHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> Optional[dict]:
        try:
            length = int(self.headers.get("Content-Length", "0") or 0)
        except ValueError:
            return None
        if length <= 0:
            return {}
        try:
            parsed = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return parsed if isinstance(parsed, dict) else None

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/status":
            if CORPUS.available:
                opponents = CORPUS.list_selectable_opponents()
                champ_count = len(CORPUS.champions)
                series_count = len(CORPUS.games_by_series)
                c9_games = len(CORPUS.games_by_team.get(C9_TEAM_ID, []))
            else:
                opponents = [
                    {
                        "id": p["id"],
                        "name": p["name"],
                        "raw_name": p.get("raw_name", p["name"]),
                        "region": p.get("region", "Sample Pro Snapshot"),
                        "games_count": p["matches_analyzed"],
                        "sample_bo5_history": p["sample_bo5_history"],
                    }
                    for p in OPPONENT_PROFILES.values()
                ]
                champ_count = len(CHAMPIONS)
                series_count = len(OPPONENT_PROFILES)
                c9_games = 34

            self._send_json(
                {
                    "app": "RiftBrief",
                    "stl_corpus": {
                        "available": CORPUS.available,
                        "series_indexed": series_count,
                        "c9_kia_games": c9_games,
                    },
                    "grid": GRID.status(),
                    "opponents": opponents,
                    "champion_count": champ_count,
                }
            )
            return

        if path == "/api/scouting":
            opp_id = (qs.get("opponent") or ["47363"])[0]
            self._send_json(build_macro_scouting_brief(opp_id, corpus=CORPUS))
            return

        if path == "/api/series_list":
            opp_id = (qs.get("opponent") or [""])[0]
            if CORPUS.available:
                self._send_json({"series": CORPUS.list_notable_series(opp_id or None)})
            else:
                prof = OPPONENT_PROFILES.get(opp_id) or OPPONENT_PROFILES["tl_lta"]
                self._send_json(
                    {
                        "series": [
                            {
                                "series_id": f"demo_{prof['id']}",
                                "label": f"Sample Bo5 • Cloud9 vs {prof['name']}",
                                "games_count": len(prof["sample_bo5_history"]),
                            }
                        ]
                    }
                )
            return

        if path == "/api/series_history":
            sid = (qs.get("series_id") or [""])[0]
            opp_id = (qs.get("opponent") or [""])[0]
            if CORPUS.available and sid in CORPUS.games_by_series:
                self._send_json(
                    {
                        "series_id": sid,
                        "games": CORPUS.get_series_fearless_history(sid, opp_id),
                    }
                )
            else:
                prof = OPPONENT_PROFILES.get(opp_id) or OPPONENT_PROFILES["tl_lta"]
                self._send_json({"series_id": sid, "games": prof["sample_bo5_history"]})
            return

        if path == "/api/grid/series":
            self._send_json(GRID.fetch_recent_lol_series(limit=5))
            return

        if path == "/favicon.ico":
            svg_icon = (
                b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36">'
                b'<rect width="36" height="36" rx="8" fill="#00AEEF"/>'
                b'<circle cx="18" cy="13" r="6" fill="none" stroke="#FFFFFF" stroke-width="3"/>'
                b'<circle cx="11.5" cy="20.5" r="5.3" fill="none" stroke="#FFFFFF" stroke-width="3"/>'
                b'<circle cx="24.5" cy="20.5" r="5.3" fill="none" stroke="#FFFFFF" stroke-width="3"/>'
                b'<path d="M11.5 25.8H23.5" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round"/>'
                b'</svg>'
            )
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml")
            self.send_header("Content-Length", str(len(svg_icon)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(svg_icon)
            return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if not target.is_relative_to(STATIC_DIR) or not target.is_file():
            self._send_json({"error": "Not found"}, status=404)
            return

        ctype, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        body = self._read_json_body()
        if body is None:
            self._send_json({"error": "Invalid JSON object payload"}, status=400)
            return

        if parsed.path == "/api/grid/key":
            GRID.set_runtime_key(
                api_key=str(body.get("api_key", "")),
                tier=str(body.get("tier", "open")),
            )
            self._send_json({"ok": True, "grid": GRID.status()})
            return

        if parsed.path == "/api/draft/analyze":
            result = analyze_fearless_draft(
                opponent_id=str(body.get("opponent_id", "47363")),
                previous_games=body.get("previous_games") or [],
                current_bans=body.get("current_bans"),
                c9_picks=body.get("c9_picks"),
                opp_picks=body.get("opp_picks"),
                c9_side=str(body.get("c9_side", "BLUE")),
                draft_actions=body.get("draft_actions"),
                series_format=str(body.get("series_format", "BO5")),
                fearless_mode=str(body.get("fearless_mode", "HARD")),
                corpus=CORPUS,
                game_number=body.get("game_number"),
            )
            self._send_json(result)
            return

        if parsed.path == "/api/draft/auto_simulate":
            raw_actions = body.get("draft_actions")
            result = auto_simulate_draft_scope(
                opponent_id=str(body.get("opponent_id", "47363")),
                previous_games=body.get("previous_games") or [],
                c9_side=str(body.get("c9_side", "BLUE")),
                draft_actions=raw_actions if isinstance(raw_actions, list) else [],
                scope=str(body.get("scope", "CURRENT")),
                series_format=str(body.get("series_format", "BO5")),
                fearless_mode=str(body.get("fearless_mode", "HARD")),
                corpus=CORPUS,
                game_number=body.get("game_number"),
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
    mode = (
        f"{len(CORPUS.games_by_series)}-series STL 2026 GRID corpus ({len(CORPUS.champions)} champs)"
        if CORPUS.available
        else "built-in snapshot"
    )
    print(f"RiftBrief running on http://{args.host}:{args.port} [{mode}]")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
