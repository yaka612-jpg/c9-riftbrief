"""GRID Esports GraphQL client with 60s TTL cache and normalized fallback.

Supports both GRID Open Access (`api-op.grid.gg`) and GRID Commercial /
Hackathon endpoints (`api.grid.gg`) via the `x-api-key` header, while keeping
the API key strictly server-side.
"""

import json
import os
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

DEFAULT_CENTRAL_OPEN_URL = "https://api-op.grid.gg/central-data/graphql"
DEFAULT_CENTRAL_FULL_URL = "https://api.grid.gg/central-data/graphql"
DEFAULT_SERIES_STATE_URL = "https://api-op.grid.gg/live-data-feed/series-state/graphql"

RECENT_LOL_SERIES_QUERY = """
query RecentLoLSeries($first: Int!) {
  allSeries(
    first: $first
    filter: { titleId: 3 }
    orderBy: StartTimeScheduled
    orderDirection: DESC
  ) {
    edges {
      node {
        id
        startTimeScheduled
        tournament {
          name
        }
        teams {
          baseInfo {
            id
            name
          }
        }
      }
    }
  }
}
"""


class GridClient:
    def __init__(self, api_key: Optional[str] = None, ttl_seconds: int = 60):
        self._api_key = (api_key or os.environ.get("GRID_API_KEY", "")).strip()
        self._tier = os.environ.get("GRID_TIER", "open").strip().lower()
        self._ttl = ttl_seconds
        self._cache: Dict[str, Any] = {}

    def set_runtime_key(self, api_key: str, tier: str = "open") -> None:
        self._api_key = api_key.strip()
        self._tier = tier.strip().lower() or "open"
        self._cache.clear()

    @property
    def has_key(self) -> bool:
        return bool(self._api_key)

    @property
    def central_url(self) -> str:
        if self._tier == "commercial":
            return DEFAULT_CENTRAL_FULL_URL
        return os.environ.get("GRID_CENTRAL_URL", DEFAULT_CENTRAL_OPEN_URL)

    def status(self) -> Dict[str, Any]:
        return {
            "connected": self.has_key,
            "mode": "live_grid_graphql" if self.has_key else "pro_snapshot_fallback",
            "endpoint": self.central_url,
            "tier": self._tier,
            "note": (
                "Live GRID GraphQL key loaded on server."
                if self.has_key
                else "Using built-in Cloud9 LTA Bo5 snapshot. Add GRID_API_KEY anytime for live GraphQL pulls."
            ),
        }

    def fetch_recent_lol_series(self, limit: int = 5) -> Dict[str, Any]:
        cache_key = f"recent_lol_{limit}_{self._tier}"
        now = time.time()
        cached = self._cache.get(cache_key)
        if cached and (now - cached["ts"] < self._ttl):
            return cached["data"]

        if not self.has_key:
            fallback = {
                "source": "pro_snapshot_fallback",
                "series": [
                    {
                        "id": "grid-demo-c9-vs-tl-bo5",
                        "tournament": "LTA Championship Bo5 Semifinal",
                        "teams": ["Cloud9", "Team Liquid"],
                        "startTimeScheduled": "2026-12-20T21:00:00Z",
                    },
                    {
                        "id": "grid-demo-c9-vs-fly-bo5",
                        "tournament": "LTA Upper Bracket Finals",
                        "teams": ["Cloud9", "FlyQuest"],
                        "startTimeScheduled": "2026-12-14T21:00:00Z",
                    },
                ],
            }
            return fallback

        payload = json.dumps(
            {"query": RECENT_LOL_SERIES_QUERY, "variables": {"first": int(limit)}}
        ).encode("utf-8")
        req = urllib.request.Request(
            self.central_url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "x-api-key": self._api_key,
                "User-Agent": "Cloud9-RiftBrief/1.0",
            },
            method="POST",
        )
        try:
            cafile = "/etc/ssl/cert.pem" if Path("/etc/ssl/cert.pem").is_file() else None
            ssl_ctx = ssl.create_default_context(cafile=cafile) if cafile else ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            edges = (
                raw.get("data", {})
                .get("allSeries", {})
                .get("edges", [])
            )
            parsed = []
            for edge in edges:
                node = edge.get("node") or {}
                teams = [
                    (t.get("baseInfo") or {}).get("name", "Unknown")
                    for t in (node.get("teams") or [])
                ]
                parsed.append(
                    {
                        "id": node.get("id", ""),
                        "tournament": (node.get("tournament") or {}).get("name", "LoL Pro Series"),
                        "teams": teams,
                        "startTimeScheduled": node.get("startTimeScheduled", ""),
                    }
                )
            result = {
                "source": "live_grid_graphql",
                "series": parsed,
                "graphql_errors": raw.get("errors"),
            }
            self._cache[cache_key] = {"ts": now, "data": result}
            return result
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
            return {
                "source": "grid_error_fallback",
                "error": f"{type(exc).__name__}: {exc}",
                "series": [
                    {
                        "id": "grid-demo-c9-vs-tl-bo5",
                        "tournament": "LTA Championship Bo5 Semifinal (Fallback)",
                        "teams": ["Cloud9", "Team Liquid"],
                        "startTimeScheduled": "2026-12-20T21:00:00Z",
                    }
                ],
            }
