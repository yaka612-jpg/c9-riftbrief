"""Official Sky's The Limit 2026 GRID LoL dataset loader (`STL_DATA_DIR`).

Streams `.jsonl.zst` feeds directly in memory via Python 3.14 `compression.zstd`
without writing any derived files to disk, strictly respecting the GRID license.
"""

import csv
import io
import json
import os
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

try:
    from compression import zstd as _zstd  # Python 3.14+ built-in
except ImportError:  # pragma: no cover
    try:
        import zstandard as _zstd  # type: ignore
    except ImportError:
        _zstd = None


@contextmanager
def _open_zst_text(zst_path: Path) -> Iterator[Any]:
    """Open a `.jsonl.zst` file as UTF-8 text on Python 3.14 (`compression.zstd`) or `<= 3.13` (`zstandard`)."""
    if _zstd is None:
        raise RuntimeError("zstd backend unavailable")
    open_fn = getattr(_zstd, "open", None)
    if callable(open_fn):
        with open_fn(zst_path, "rt", encoding="utf-8") as fh:
            yield fh
        return
    with open(zst_path, "rb") as raw_fh:
        dctx = _zstd.ZstdDecompressor()
        with dctx.stream_reader(raw_fh) as reader:
            with io.TextIOWrapper(reader, encoding="utf-8") as text_fh:
                yield text_fh

from engine.ddragon_map import champ_icon_url, champ_splash_url
from engine.pro_dataset import ROLES

C9_TEAM_ID = "47351"  # Cloud9 Kia in official GRID meta/teams.csv

# Role mapping covering all 155 champions in official GRID 2025-2026 meta/characters.csv
CHAMP_ROLE_HINTS: Dict[str, List[str]] = {
    # TOP
    "Aatrox": ["TOP"], "Ambessa": ["TOP", "MID"], "Camille": ["TOP"], "Cho'Gath": ["TOP", "MID"],
    "Darius": ["TOP"], "Dr. Mundo": ["TOP", "JGL"], "Fiora": ["TOP"], "Gangplank": ["TOP"],
    "Garen": ["TOP"], "Gnar": ["TOP"], "Gragas": ["TOP", "JGL"], "Gwen": ["TOP"],
    "Irelia": ["TOP", "MID"], "Jax": ["TOP", "JGL"], "Jayce": ["TOP", "MID"], "K'Sante": ["TOP"],
    "Kennen": ["TOP"], "Kled": ["TOP"], "Malphite": ["TOP"], "Mordekaiser": ["TOP"],
    "Nasus": ["TOP"], "Olaf": ["TOP", "JGL"], "Ornn": ["TOP"], "Quinn": ["TOP"],
    "Renekton": ["TOP"], "Riven": ["TOP"], "Rumble": ["TOP"], "Sett": ["TOP", "SUP"],
    "Shen": ["TOP", "SUP"], "Singed": ["TOP"], "Sion": ["TOP"], "Tryndamere": ["TOP"],
    "Urgot": ["TOP"], "Vladimir": ["TOP", "MID"], "Volibear": ["TOP", "JGL"], "Yorick": ["TOP"],
    "Zaahen": ["TOP", "JGL"],
    # JGL
    "Amumu": ["JGL", "SUP"], "Diana": ["JGL", "MID"], "Ekko": ["JGL", "MID"], "Elise": ["JGL", "SUP"],
    "Fiddlesticks": ["JGL"], "Hecarim": ["JGL"], "Ivern": ["JGL"], "Jarvan IV": ["JGL"],
    "Karthus": ["JGL"], "Kha'Zix": ["JGL"], "Kindred": ["JGL"], "Lee Sin": ["JGL"],
    "Lillia": ["JGL"], "Maokai": ["JGL", "SUP"], "Naafiri": ["JGL", "MID"], "Nidalee": ["JGL"],
    "Nocturne": ["JGL"], "Pantheon": ["JGL", "SUP", "MID"], "Poppy": ["SUP", "JGL", "TOP"],
    "Qiyana": ["JGL", "MID"], "Rammus": ["JGL"], "Rek'Sai": ["JGL"], "Sejuani": ["JGL"],
    "Shyvana": ["JGL"], "Skarner": ["JGL", "TOP"], "Trundle": ["JGL", "TOP"], "Udyr": ["JGL", "TOP"],
    "Vi": ["JGL"], "Viego": ["JGL"], "Warwick": ["JGL", "TOP"], "Wukong": ["JGL"],
    "Xin Zhao": ["JGL"], "Zac": ["JGL", "TOP"], "Zyra": ["JGL", "SUP"], "Locke": ["JGL", "MID"],
    # MID
    "Ahri": ["MID"], "Akali": ["MID", "TOP"], "Anivia": ["MID"], "Annie": ["MID"],
    "Aurelion Sol": ["MID"], "Aurora": ["MID", "TOP"], "Azir": ["MID"], "Cassiopeia": ["MID"],
    "Corki": ["MID", "BOT"], "Galio": ["MID", "SUP"], "Hwei": ["MID", "BOT"], "Kassadin": ["MID"],
    "LeBlanc": ["MID"], "Lissandra": ["MID"], "Malzahar": ["MID"], "Mel": ["MID", "SUP"],
    "Orianna": ["MID"], "Ryze": ["MID"], "Sylas": ["MID"], "Syndra": ["MID"],
    "Taliyah": ["MID", "JGL"], "Talon": ["MID", "JGL"], "Twisted Fate": ["MID"], "Veigar": ["MID"],
    "Vex": ["MID"], "Viktor": ["MID"], "Xerath": ["MID", "SUP"], "Yasuo": ["MID", "TOP"],
    "Yone": ["MID", "TOP"], "Zed": ["MID", "JGL"], "Zoe": ["MID"],
    # BOT
    "Aphelios": ["BOT"], "Ashe": ["BOT", "SUP"], "Caitlyn": ["BOT"], "Draven": ["BOT"],
    "Ezreal": ["BOT"], "Jhin": ["BOT"], "Jinx": ["BOT"], "Kai'Sa": ["BOT"],
    "Kalista": ["BOT"], "Kog'Maw": ["BOT"], "Lucian": ["BOT", "MID"], "Miss Fortune": ["BOT"],
    "Nilah": ["BOT"], "Senna": ["BOT", "SUP"], "Sivir": ["BOT"], "Smolder": ["BOT", "MID", "TOP"],
    "Tristana": ["MID", "BOT"], "Twitch": ["BOT"], "Varus": ["BOT"], "Vayne": ["BOT", "TOP"],
    "Xayah": ["BOT"], "Yunara": ["BOT"], "Zeri": ["BOT"], "Ziggs": ["BOT", "MID"],
    # SUP
    "Alistar": ["SUP"], "Bard": ["SUP"], "Blitzcrank": ["SUP"], "Brand": ["SUP", "JGL"],
    "Braum": ["SUP"], "Janna": ["SUP"], "Karma": ["SUP", "MID"], "Leona": ["SUP"],
    "Lulu": ["SUP"], "Lux": ["SUP", "MID"], "Milio": ["SUP"], "Morgana": ["SUP"],
    "Nami": ["SUP"], "Nautilus": ["SUP"], "Neeko": ["SUP", "MID"], "Pyke": ["SUP"],
    "Rakan": ["SUP"], "Rell": ["SUP"], "Renata Glasc": ["SUP"], "Seraphine": ["SUP", "BOT"],
    "Sona": ["SUP"], "Soraka": ["SUP"], "Swain": ["SUP", "MID"], "Tahm Kench": ["SUP", "TOP"],
    "Taric": ["SUP"], "Thresh": ["SUP"], "Yuumi": ["SUP"], "Zilean": ["SUP", "MID"],
}

AP_CHAMPS: Set[str] = {
    "Ahri", "Akali", "Anivia", "Annie", "Aurelion Sol", "Aurora", "Azir", "Brand",
    "Cassiopeia", "Diana", "Ekko", "Elise", "Fiddlesticks", "Gragas", "Gwen", "Hwei",
    "Karthus", "Kassadin", "Kennen", "LeBlanc", "Lillia", "Lissandra", "Lux", "Malzahar",
    "Maokai", "Mel", "Mordekaiser", "Morgana", "Neeko", "Nidalee", "Orianna", "Rumble",
    "Ryze", "Seraphine", "Shyvana", "Singed", "Swain", "Sylas", "Syndra", "Taliyah",
    "Veigar", "Vex", "Viktor", "Vladimir", "Xerath", "Ziggs", "Zoe", "Zyra",
}

FRONTLINE_CHAMPS: Set[str] = {
    "Alistar", "Amumu", "Braum", "Cho'Gath", "Dr. Mundo", "Galio", "Gnar", "Gragas",
    "Jarvan IV", "K'Sante", "Leona", "Malphite", "Maokai", "Nautilus", "Ornn", "Poppy",
    "Rakan", "Rammus", "Rell", "Renekton", "Sejuani", "Sett", "Shen", "Sion", "Skarner",
    "Tahm Kench", "Taric", "Thresh", "Trundle", "Udyr", "Volibear", "Wukong", "Xin Zhao", "Zac",
}


def slugify_champ(name: str) -> str:
    return "".join(ch.lower() for ch in name if ch.isalnum())


class StlGridCorpus:
    """In-memory index over `stl-hackathon-2026-grid-starter` (`meta/` + `lol/`)."""

    def __init__(self, data_dir: Optional[Path] = None):
        default_dir = Path(__file__).resolve().parent.parent.parent / "stl-hackathon-2026-grid-starter"
        env_dir = os.environ.get("STL_DATA_DIR", "").strip()
        if data_dir is not None:
            self.data_dir = Path(data_dir).expanduser().resolve()
        elif env_dir:
            self.data_dir = Path(env_dir).expanduser().resolve()
        else:
            self.data_dir = default_dir
        has_corpus_files = (
            (self.data_dir / "meta" / "games.csv").is_file()
            and (self.data_dir / "lol" / "series.csv").is_file()
        )
        if has_corpus_files and _zstd is None:
            print(
                f"[RiftBrief] Warning: Found GRID dataset at {self.data_dir}, "
                "but Python < 3.14 lacks built-in 'compression.zstd' and 'zstandard' is not installed. "
                "Run 'pip install zstandard' to enable full GRID streaming (falling back to built-in pro snapshot).",
                file=sys.stderr,
            )
        self.available = bool(_zstd is not None and has_corpus_files)
        self.teams: Dict[str, Dict[str, Any]] = {}
        self.champions: List[Dict[str, Any]] = []
        self.champ_by_slug: Dict[str, Dict[str, Any]] = {}
        self.games_by_team: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.games_by_series: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.rosters_by_game: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
        self.player_champ_stats: Dict[str, Dict[str, Dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: {"games": 0, "wins": 0})
        )
        self.global_champ_stats: Dict[str, Dict[str, int]] = defaultdict(
            lambda: {"games": 0, "wins": 0}
        )
        self.player_role_votes: Dict[str, Counter] = defaultdict(Counter)
        self.player_names: Dict[str, str] = {}
        self.series_index: Dict[str, Dict[str, Any]] = {}
        self._telemetry_cache: Dict[str, Dict[str, Any]] = {}
        self._series_detail_cache: Dict[str, Dict[str, Any]] = {}

        if self.available:
            self._load_metadata()

    def _load_metadata(self) -> None:
        meta = self.data_dir / "meta"
        with open(meta / "characters.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["title"] != "lol":
                    continue
                name = row["name"].strip()
                slug = slugify_champ(name)
                roles = CHAMP_ROLE_HINTS.get(name, ["MID"])
                tags = []
                if name in AP_CHAMPS:
                    tags.append("ap")
                if name in FRONTLINE_CHAMPS:
                    tags.append("frontline")
                item = {
                    "id": slug,
                    "grid_character_id": row["character_id"],
                    "name": name,
                    "roles": roles,
                    "tags": tags,
                    "pro_games": int(row["games_played"] or 0),
                    "icon": champ_icon_url(slug),
                    "splash": champ_splash_url(slug),
                }
                self.champions.append(item)
                self.champ_by_slug[slug] = item

        self.champions.sort(key=lambda c: c["name"])

        with open(meta / "teams.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["title"] != "lol":
                    continue
                tid = row["team_id"]
                self.teams[tid] = {
                    "id": tid,
                    "name": row["name"].strip(),
                    "series_count": int(row["series_count"] or 0),
                    "events": row["events"],
                    "last_seen": row["last_seen"],
                }

        with open(self.data_dir / "lol" / "series.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.series_index[row["series_id"]] = row

        valid_game_winners: Dict[Tuple[str, str], str] = {}
        with open(meta / "games.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["title"] != "lol" or row["session_valid"] != "True" or row["finished"] != "True":
                    continue
                key = (row["series_id"], row["game_id"])
                valid_game_winners[key] = row["winner_team_id"]
                self.games_by_series[row["series_id"]].append(row)
                self.games_by_team[row["team1_id"]].append(row)
                self.games_by_team[row["team2_id"]].append(row)

        for sid in self.games_by_series:
            self.games_by_series[sid].sort(key=lambda g: int(g["game_number"]))

        with open(meta / "rosters.csv", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["title"] != "lol" or row["participation_status"] != "active":
                    continue
                key = (row["series_id"], row["game_id"])
                if key not in valid_game_winners:
                    continue
                winner_tid = valid_game_winners[key]
                pid = row["player_id"]
                pname = row["player_name"].strip()
                cname = row["character_name"].strip()
                cslug = slugify_champ(cname)
                self.player_names[pid] = pname
                self.rosters_by_game[key].append(row)
                st = self.player_champ_stats[pid][cslug]
                st["games"] += 1
                gst = self.global_champ_stats[cslug]
                gst["games"] += 1
                if row["team_id"] == winner_tid:
                    st["wins"] += 1
                    gst["wins"] += 1
                primary_role = CHAMP_ROLE_HINTS.get(cname, ["MID"])[0]
                self.player_role_votes[pid][primary_role] += 1

        for row in self.champions:
            gst = self.global_champ_stats.get(row["id"], {"games": 0, "wins": 0})
            g_cnt = gst["games"]
            row["global_wr"] = round((gst["wins"] + 2.5) / (g_cnt + 5.0), 3) if g_cnt else 0.50
            row["pro_games"] = g_cnt or row.get("pro_games", 0)

    def list_selectable_opponents(self) -> List[Dict[str, Any]]:
        """Return all valid pro teams grouped by league (LCS/LTA North first, then LCK, LEC, LTA South)."""
        candidates = []
        for tid, t in self.teams.items():
            g_cnt = len(self.games_by_team.get(tid, []))
            if tid == C9_TEAM_ID or g_cnt < 3:
                continue
            ev = t["events"]
            if ("LCS" in ev) or ("LTA North" in ev):
                region_tag = "LCS / LTA North"
                reg_order = 0
            elif "LCK" in ev:
                region_tag = "LCK (Korea)"
                reg_order = 1
            elif "LEC" in ev:
                region_tag = "LEC (Europe)"
                reg_order = 2
            else:
                region_tag = "LTA South / Pro"
                reg_order = 3
            candidates.append(
                {
                    "id": tid,
                    "name": f"{t['name']} ({region_tag})",
                    "raw_name": t["name"],
                    "region": region_tag,
                    "reg_order": reg_order,
                    "games_count": g_cnt,
                    "series_count": t["series_count"],
                }
            )
        candidates.sort(key=lambda x: (x["reg_order"], -x["games_count"], x["raw_name"]))
        return candidates

    def list_notable_series(self, opponent_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return real multi-game Bo3/Bo5 series (prioritizing Cloud9 Kia vs opponent)."""
        out = []
        for sid, games in self.games_by_series.items():
            if len(games) < 2:
                continue
            g0 = games[0]
            tids = {g0["team1_id"], g0["team2_id"]}
            if opponent_id and opponent_id not in tids:
                continue
            has_c9 = C9_TEAM_ID in tids
            has_opp = bool(opponent_id and opponent_id in tids)
            smeta = self.series_index.get(sid, {})
            out.append(
                {
                    "series_id": sid,
                    "label": f"{g0['started_at'][:10]} • {g0['team1_name']} vs {g0['team2_name']} ({len(games)}G, Patch {g0['patch']})",
                    "event": smeta.get("event", "Pro Series"),
                    "stage": smeta.get("stage", ""),
                    "games_count": len(games),
                    "started_at": g0["started_at"],
                    "has_c9": has_c9,
                    "has_opp": has_opp,
                    "both": has_c9 and has_opp,
                }
            )
        out.sort(key=lambda s: (not s["both"], not s["has_opp"], not s["has_c9"], -s["games_count"], s["started_at"]), reverse=False)
        # Keep sort stable with newest date inside priority buckets
        out.sort(
            key=lambda s: (
                0 if s["both"] else (1 if s["has_opp"] else (2 if s["has_c9"] else 3)),
                -int(s["started_at"][:10].replace("-", "")),
                -s["games_count"],
            )
        )
        return out[:15]

    def _assign_five_roles(self, player_ids: List[str]) -> Dict[str, str]:
        """Assign TOP/JGL/MID/BOT/SUP 1-to-1 across a 5-player lineup."""
        pairs = []
        for pid in player_ids:
            total = sum(self.player_role_votes[pid].values()) or 1
            for r in ROLES:
                conf = self.player_role_votes[pid][r] / total
                pairs.append((conf, pid, r))
        pairs.sort(reverse=True)
        assigned_role_to_pid: Dict[str, str] = {}
        used_pids: Set[str] = set()
        for _, pid, role in pairs:
            if role not in assigned_role_to_pid and pid not in used_pids:
                assigned_role_to_pid[role] = pid
                used_pids.add(pid)
        rem_pids = [p for p in player_ids if p not in used_pids]
        for r in ROLES:
            if r not in assigned_role_to_pid and rem_pids:
                assigned_role_to_pid[r] = rem_pids.pop(0)
        return assigned_role_to_pid

    def get_active_roster_pools(self, team_id: str) -> Dict[str, Dict[str, Any]]:
        """Extract the team's active 5-player lineup and real 2025-2026 champion pools."""
        cache = getattr(self, "_roster_pool_cache", None)
        if cache is None:
            cache = {}
            self._roster_pool_cache = cache
        if team_id in cache:
            return cache[team_id]

        team_games = sorted(
            self.games_by_team.get(team_id, []),
            key=lambda g: g["started_at"],
            reverse=True,
        )
        recent_counts: Counter = Counter()
        for g in team_games[:14]:
            for r in self.rosters_by_game.get((g["series_id"], g["game_id"]), []):
                if r["team_id"] == team_id:
                    recent_counts[r["player_id"]] += 1
        top5_pids = [pid for pid, _ in recent_counts.most_common(5)]
        role_map = self._assign_five_roles(top5_pids)

        pools: Dict[str, Dict[str, Any]] = {}
        for role in ROLES:
            pid = role_map.get(role, "")
            pname = self.player_names.get(pid, f"{role} Starter")
            cstats = self.player_champ_stats.get(pid, {})
            picks = []
            for slug, st in cstats.items():
                if slug not in self.champ_by_slug:
                    continue
                games_n = st["games"]
                wr = st["wins"] / games_n if games_n else 0.0
                if games_n >= 4 and wr >= 0.55:
                    tier = "S"
                elif games_n >= 3 or (games_n >= 2 and wr >= 0.5):
                    tier = "A"
                else:
                    tier = "B"
                picks.append(
                    {
                        "id": slug,
                        "name": self.champ_by_slug[slug]["name"],
                        "games": games_n,
                        "wins": st["wins"],
                        "wr": round(wr, 3),
                        "tier": tier,
                    }
                )
            picks.sort(
                key=lambda x: (
                    0 if x["tier"] == "S" else (1 if x["tier"] == "A" else 2),
                    -x["games"],
                    -x["wr"],
                    -self.champ_by_slug[x["id"]].get("global_wr", 0.5),
                )
            )
            sa_now = sum(1 for p in picks if p["tier"] in ("S", "A"))
            if sa_now < 3:
                for p in picks:
                    if p["tier"] == "B":
                        p["tier"] = "A"
                        sa_now += 1
                        if sa_now >= 3:
                            break
            if len(picks) < 4 or sa_now < 3:
                seen_slugs = {p["id"] for p in picks}
                role_priors = sorted(
                    (c for c in self.champions if c["roles"][0] == role and c["id"] not in seen_slugs),
                    key=lambda c: (-c.get("pro_games", 0), -c.get("global_wr", 0.5)),
                )
                for c in role_priors:
                    if len(picks) >= 4 and sa_now >= 3:
                        break
                    tier_add = "A" if sa_now < 3 else "B"
                    if tier_add == "A":
                        sa_now += 1
                    picks.append(
                        {
                            "id": c["id"],
                            "name": c["name"],
                            "games": 1,
                            "wins": 0,
                            "wr": round(c.get("global_wr", 0.5), 3),
                            "tier": tier_add,
                        }
                    )
            picks.sort(
                key=lambda x: (
                    0 if x["tier"] == "S" else (1 if x["tier"] == "A" else 2),
                    -x["games"],
                    -x["wr"],
                    -self.champ_by_slug[x["id"]].get("global_wr", 0.5),
                )
            )
            b_tier = [p for p in picks if p["tier"] == "B"]
            drop_wr = (
                sum(p["wins"] for p in b_tier) / max(1, sum(p["games"] for p in b_tier))
                if b_tier
                else 0.36
            )
            pools[role] = {
                "player_id": pid,
                "player": pname,
                "picks": picks[:10],
                "s_a_count": sum(1 for p in picks if p["tier"] in ("S", "A")),
                "drop_off_wr": round(min(0.48, max(0.25, drop_wr)), 2),
            }
        cache[team_id] = pools
        return pools

    def _scan_series_final_state(self, series_id: str) -> Optional[Dict[str, Any]]:
        if series_id in self._series_detail_cache:
            return self._series_detail_cache[series_id]
        smeta = self.series_index.get(series_id)
        if not smeta:
            return None
        zst_path = self.data_dir / smeta["file"]
        if not zst_path.is_file() or _zstd is None:
            return None

        # Handle two-session files (e.g., 2885343 where session 1 is valid and session 2 is fragment)
        best_state: Optional[Dict[str, Any]] = None
        last_full_line: Optional[str] = None
        with _open_zst_text(zst_path) as f:
            for line in f:
                if '"grid-started-feed"' in line and last_full_line is not None:
                    cand = self._extract_state_from_line(last_full_line)
                    if cand and (best_state is None or len(cand.get("games", [])) > len(best_state.get("games", []))):
                        best_state = cand
                    last_full_line = None
                if '"includesFullState":true' in line and '"seriesState":{' in line:
                    last_full_line = line
        if last_full_line is not None:
            cand = self._extract_state_from_line(last_full_line)
            if cand and (best_state is None or len(cand.get("games", [])) >= len(best_state.get("games", []))):
                best_state = cand

        if best_state:
            self._series_detail_cache[series_id] = best_state
        return best_state

    @staticmethod
    def _extract_state_from_line(line: str) -> Optional[Dict[str, Any]]:
        env = json.loads(line)
        states = [
            e["seriesState"]
            for e in env.get("events", [])
            if e.get("includesFullState") and isinstance(e.get("seriesState"), dict)
        ]
        return states[-1] if states else None

    def get_series_fearless_history(self, series_id: str, opponent_id: str) -> List[Dict[str, Any]]:
        """Return per-game picks and bans for a real historical Bo3/Bo5 series."""
        games = self.games_by_series.get(series_id, [])
        state = self._scan_series_final_state(series_id)
        bans_by_gnum: Dict[int, List[str]] = defaultdict(list)
        bans_by_gnum_drafter: Dict[int, List[Tuple[str, str]]] = defaultdict(list)
        if state:
            for idx, g in enumerate(state.get("games", []), start=1):
                for da in g.get("draftActions") or []:
                    if da.get("type") == "ban":
                        cname = ((da.get("draftable") or {}).get("name") or "").strip()
                        drafter_id = str((da.get("drafter") or {}).get("id") or "")
                        slug = slugify_champ(cname)
                        if slug in self.champ_by_slug:
                            bans_by_gnum[idx].append(slug)
                            bans_by_gnum_drafter[idx].append((drafter_id, slug))

        history = []
        for g in games:
            gnum = int(g["game_number"])
            rosters = self.rosters_by_game.get((series_id, g["game_id"]), [])
            t1_id, t2_id = g["team1_id"], g["team2_id"]
            if opponent_id and opponent_id in (t1_id, t2_id):
                eff_opp_id = opponent_id
            elif C9_TEAM_ID in (t1_id, t2_id):
                eff_opp_id = t2_id if t1_id == C9_TEAM_ID else t1_id
            else:
                eff_opp_id = t2_id
            c9_side_picks = []
            opp_side_picks = []
            for r in rosters:
                slug = slugify_champ(r["character_name"].strip())
                if slug not in self.champ_by_slug:
                    continue
                if r["team_id"] == eff_opp_id:
                    opp_side_picks.append(slug)
                else:
                    c9_side_picks.append(slug)
            winner_name = g["team1_name"] if g["winner_team_id"] == g["team1_id"] else g["team2_name"]
            c9_side_bans = [
                slug
                for drafter_id, slug in bans_by_gnum_drafter.get(gnum, [])
                if drafter_id and drafter_id != str(eff_opp_id)
            ]
            history.append(
                {
                    "game": gnum,
                    "patch": g["patch"],
                    "winner": winner_name,
                    "c9_picks": c9_side_picks,
                    "opp_picks": opp_side_picks,
                    "c9_bans": c9_side_bans,
                    "bans": bans_by_gnum.get(gnum, []),
                }
            )
        return history

    def compute_team_telemetry(self, team_id: str, max_recent_series: int = 8) -> Dict[str, Any]:
        """Compute macro & draft tendencies from `meta/games.csv` + streaming `.jsonl.zst`."""
        if team_id in self._telemetry_cache:
            return self._telemetry_cache[team_id]

        tgames = sorted(
            self.games_by_team.get(team_id, []),
            key=lambda g: g["started_at"],
            reverse=True,
        )
        blue_g = blue_w = red_g = red_w = deep_g = deep_w = 0
        recent_sids: List[str] = []
        for g in tgames:
            is_t1 = g["team1_id"] == team_id
            side = g["team1_side"] if is_t1 else g["team2_side"]
            won = g["winner_team_id"] == team_id
            if side == "blue":
                blue_g += 1
                blue_w += int(won)
            else:
                red_g += 1
                red_w += int(won)
            if int(g["game_number"]) >= 3:
                deep_g += 1
                deep_w += int(won)
            if g["series_id"] not in recent_sids and len(recent_sids) < max_recent_series:
                recent_sids.append(g["series_id"])

        # Stream last full state of recent `.jsonl.zst` series for rich objective & draft metrics
        sampled_games = 0
        first_grub = first_drake = first_herald = first_tower = first_blood = baron_games = 0
        grub_total = top_plates = mid_plates = bot_plates = top_scuttle = bot_scuttle = 0
        own_bans: Counter = Counter()
        against_bans: Counter = Counter()
        prio_picks: Counter = Counter()

        for sid in recent_sids:
            state = self._scan_series_final_state(sid)
            if not state:
                continue
            for g in state.get("games", []):
                if not g.get("finished") or g.get("forfeited"):
                    continue
                teams_arr = g.get("teams") or []
                my_team = next((t for t in teams_arr if str(t.get("id")) == str(team_id)), None)
                if not my_team:
                    continue
                sampled_games += 1
                if my_team.get("firstKill"):
                    first_blood += 1
                objs = {o.get("type"): o for o in (my_team.get("objectives") or [])}
                if (objs.get("slayVoidGrub") or {}).get("completedFirst"):
                    first_grub += 1
                grub_total += int((objs.get("slayVoidGrub") or {}).get("completionCount") or 0)
                if (objs.get("slayDragon") or {}).get("completedFirst"):
                    first_drake += 1
                if (objs.get("slayRiftHerald") or {}).get("completedFirst"):
                    first_herald += 1
                if (objs.get("destroyTower") or {}).get("completedFirst"):
                    first_tower += 1
                if int((objs.get("slayBaron") or {}).get("completionCount") or 0) > 0:
                    baron_games += 1
                top_plates += int((objs.get("destroyTurretPlateTop1") or {}).get("completionCount") or 0)
                mid_plates += int((objs.get("destroyTurretPlateMid1") or {}).get("completionCount") or 0)
                bot_plates += int((objs.get("destroyTurretPlateBot1") or {}).get("completionCount") or 0)
                top_scuttle += int((objs.get("slayRiftScuttlerTop") or {}).get("completionCount") or 0)
                bot_scuttle += int((objs.get("slayRiftScuttlerBot") or {}).get("completionCount") or 0)

                for da in g.get("draftActions") or []:
                    seq = int(da.get("sequenceNumber") or 0)
                    drafter_id = str((da.get("drafter") or {}).get("id") or "")
                    cname = ((da.get("draftable") or {}).get("name") or "").strip()
                    if not cname:
                        continue
                    if da.get("type") == "ban":
                        if drafter_id == str(team_id) and seq <= 6:
                            own_bans[cname] += 1
                        elif drafter_id != str(team_id) and seq <= 6:
                            against_bans[cname] += 1
                    elif da.get("type") == "pick" and drafter_id == str(team_id) and seq <= 9:
                        prio_picks[cname] += 1

        denom = max(1, sampled_games)
        plate_lanes = [("Top", top_plates), ("Mid", mid_plates), ("Bot", bot_plates)]
        plate_lanes.sort(key=lambda x: x[1], reverse=True)

        metrics = {
            "team_id": team_id,
            "team_name": (self.teams.get(team_id) or {}).get("name", team_id),
            "total_games": len(tgames),
            "sampled_telemetry_games": sampled_games,
            "sampled_series_ids": recent_sids,
            "blue_win_rate": round(blue_w / max(1, blue_g), 3),
            "red_win_rate": round(red_w / max(1, red_g), 3),
            "blue_record": f"{blue_w}W-{blue_g - blue_w}L",
            "red_record": f"{red_w}W-{red_g - red_w}L",
            "deep_win_rate": round(deep_w / max(1, deep_g), 3) if deep_g else 0.5,
            "deep_record": f"{deep_w}W-{deep_g - deep_w}L" if deep_g else "0W-0L",
            "first_grub_rate": round(first_grub / denom, 3),
            "avg_grubs": round(grub_total / denom, 1),
            "first_drake_rate": round(first_drake / denom, 3),
            "first_herald_rate": round(first_herald / denom, 3),
            "first_tower_rate": round(first_tower / denom, 3),
            "first_blood_rate": round(first_blood / denom, 3),
            "baron_game_rate": round(baron_games / denom, 3),
            "top_river_bias": round(top_scuttle / max(1, top_scuttle + bot_scuttle), 3),
            "focus_plate_lane": plate_lanes[0][0],
            "top_own_bans": [f"{n} ({c})" for n, c in own_bans.most_common(3)],
            "top_respect_bans_against": [f"{n} ({c})" for n, c in against_bans.most_common(3)],
            "top_first_rotation_picks": [f"{n} ({c})" for n, c in prio_picks.most_common(3)],
        }
        self._telemetry_cache[team_id] = metrics
        return metrics

    def build_live_scouting_brief(self, team_id: str) -> Dict[str, Any]:
        m = self.compute_team_telemetry(team_id)
        grub_pct = round(m["first_grub_rate"] * 100)
        drake_pct = round(m["first_drake_rate"] * 100)
        herald_pct = round(m["first_herald_rate"] * 100)
        fb_pct = round(m["first_blood_rate"] * 100)
        ft_pct = round(m["first_tower_rate"] * 100)
        baron_pct = round(m["baron_game_rate"] * 100)
        blue_pct = round(m["blue_win_rate"] * 100)
        red_pct = round(m["red_win_rate"] * 100)
        deep_pct = round(m["deep_win_rate"] * 100)
        top_river_pct = round(m["top_river_bias"] * 100)

        early_detail = (
            f"1st Voidgrubs {grub_pct}% (avg {m['avg_grubs']} grubs) vs 1st Drake {drake_pct}% • "
            f"Top-river crab share {top_river_pct}% • First Blood {fb_pct}%."
        )
        if grub_pct >= drake_pct + 12:
            counter_call = (
                f"Heavy top-river & {m['focus_plate_lane']}-plate pressure (Herald {herald_pct}%) — "
                f"contest 6:00 grubs with strong mid/jungle 2v2 or cross-map bot plates + 1st Drake."
            )
        else:
            counter_call = (
                f"Bot-river & Drake stacker (1st Drake {drake_pct}%, focus {m['focus_plate_lane']} plates) — "
                f"ward bot river early and trade free top Voidgrubs."
            )

        draft_habit = (
            f"1st-Rotation Priorities: {', '.join(m['top_first_rotation_picks']) or 'Flex Meta'} • "
            f"Their Phase-1 Bans: {', '.join(m['top_own_bans']) or 'N/A'} • "
            f"Pro Respect Bans vs Them: {', '.join(m['top_respect_bans_against']) or 'N/A'}."
        )
        side_detail = (
            f"Blue {blue_pct}% ({m['blue_record']}) vs Red {red_pct}% ({m['red_record']}) • "
            f"Game 3–5 Series Win Rate: {deep_pct}% ({m['deep_record']}) • "
            f"1st Tower {ft_pct}% / Baron Secure {baron_pct}%."
        )

        return {
            "source": "official_stl_2026_zst",
            "opponent_id": team_id,
            "opponent_name": m["team_name"],
            "matches_analyzed": m["total_games"],
            "telemetry_games": m["sampled_telemetry_games"],
            "headline_bullets": [
                {"label": "Early River & Objectives", "detail": early_detail},
                {"label": "Cloud9 Kia Counter-Call", "detail": counter_call},
                {"label": "Real Draft Habits (GRID)", "detail": draft_habit},
                {"label": "Side Split & Bo5 Stamina", "detail": side_detail},
            ],
        }
