"""Blueprint B Engine: Highest Win-Rate Advisor, Opponent Denial & Bo3/Bo5 Planner.

All statistical modeling (Bayesian empirical shrinkage win-rate estimation,
opponent comfort choke optimization, and non-overlapping Bo3/Bo5 Fearless
allocation) stays strictly in Python; outputs concise visual cards & bullets.
"""

from itertools import permutations
from typing import Any, Dict, List, Optional, Set, Tuple

from engine.ddragon_map import champ_icon_url, champ_splash_url
from engine.pro_dataset import (
    C9_ROSTER_COMFORT,
    CHAMP_BY_ID,
    CHAMPIONS,
    OPPONENT_PROFILES,
    ROLES,
)
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus

# Official LoL Esports 20-Turn Tournament Draft Order
PRO_DRAFT_SEQUENCE: List[Tuple[str, str, str]] = [
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    ("BLUE", "PICK", "Pick Phase 1 • B1"),
    ("RED", "PICK", "Pick Phase 1 • R1"),
    ("RED", "PICK", "Pick Phase 1 • R2"),
    ("BLUE", "PICK", "Pick Phase 1 • B2"),
    ("BLUE", "PICK", "Pick Phase 1 • B3"),
    ("RED", "PICK", "Pick Phase 1 • R3"),
    ("RED", "BAN", "Ban Phase 2"),
    ("BLUE", "BAN", "Ban Phase 2"),
    ("RED", "BAN", "Ban Phase 2"),
    ("BLUE", "BAN", "Ban Phase 2"),
    ("RED", "PICK", "Pick Phase 2 • R4"),
    ("BLUE", "PICK", "Pick Phase 2 • B4"),
    ("BLUE", "PICK", "Pick Phase 2 • B5"),
    ("RED", "PICK", "Pick Phase 2 • R5"),
]


def _shrunk_wr(raw_wr: float, games: int, global_wr: float = 0.51) -> float:
    """Empirical Bayes smoothed win rate blending player record with pro meta prior."""
    wins = raw_wr * games
    return (wins + 2.5 * global_wr) / (games + 2.5)


def _dedup_valid_ids(raw_ids: Any, allowed: Set[str]) -> List[str]:
    if not isinstance(raw_ids, (list, tuple)):
        return []
    out: List[str] = []
    seen: Set[str] = set()
    for item in raw_ids:
        cid = str(item) if item is not None else ""
        if cid in allowed and cid not in seen:
            out.append(cid)
            seen.add(cid)
    return out


def _parse_optional_game_number(raw_gn: Any, total_matches: int) -> Optional[int]:
    """Parse optional 1-indexed game_number while ignoring booleans, blank strings, and non-finite values."""
    if raw_gn is None or isinstance(raw_gn, bool):
        return None
    if isinstance(raw_gn, (int, float)):
        try:
            parsed_num = int(raw_gn)
        except (TypeError, ValueError, OverflowError):
            return None
        return max(1, min(total_matches, parsed_num))
    if isinstance(raw_gn, str):
        s = raw_gn.strip()
        if not s:
            return None
        try:
            parsed_num = int(float(s))
        except (TypeError, ValueError, OverflowError):
            return None
        return max(1, min(total_matches, parsed_num))
    return None


def _sanitize_previous_games(
    previous_games: Any,
    valid_ids: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    """Drop null/malformed game entries and normalize pick/ban slug lists."""
    allowed = valid_ids if valid_ids is not None else set(CHAMP_BY_ID.keys())
    if not isinstance(previous_games, (list, tuple)):
        return []
    cleaned: List[Dict[str, Any]] = []
    for g in previous_games:
        if not isinstance(g, dict):
            continue
        raw_gnum = g.get("game")
        gnum = raw_gnum if isinstance(raw_gnum, int) and raw_gnum > 0 else (len(cleaned) + 1)
        entry: Dict[str, Any] = {
            "game": gnum,
            "c9_picks": _dedup_valid_ids(g.get("c9_picks"), allowed),
            "opp_picks": _dedup_valid_ids(g.get("opp_picks"), allowed),
            "c9_bans": _dedup_valid_ids(g.get("c9_bans"), allowed),
            "bans": _dedup_valid_ids(g.get("bans"), allowed),
        }
        if g.get("winner"):
            entry["winner"] = str(g["winner"])
        if g.get("patch"):
            entry["patch"] = str(g["patch"])
        if g.get("synthesized"):
            entry["synthesized"] = True
        cleaned.append(entry)
    return cleaned


def _remaining_matches_phrase(m_num: int, total_matches: int) -> str:
    if m_num >= total_matches:
        return ""
    if m_num + 1 == total_matches:
        return f"Match {total_matches}"
    return f"Matches {m_num + 1}–{total_matches}"


def _build_comfort_and_threat_lookups(
    c9_pools: Dict[str, Dict[str, Any]],
    opp_pools: Dict[str, Dict[str, Any]],
    champ_map: Dict[str, Dict[str, Any]],
) -> Tuple[Dict[str, Tuple[str, float, int]], Dict[str, Tuple[str, str, int]]]:
    c9_lookup: Dict[str, Tuple[str, float, int]] = {}
    for r in ROLES:
        player = c9_pools.get(r, {}).get("player", f"C9 {r}")
        for p in c9_pools.get(r, {}).get("picks", []):
            cid = p.get("id", "")
            if cid not in champ_map:
                continue
            g_wr = champ_map[cid].get("global_wr", 0.51)
            est = _shrunk_wr(p["wr"], p["games"], g_wr)
            prev = c9_lookup.get(cid)
            if prev is None or est > prev[1]:
                c9_lookup[cid] = (player, est, int(p["games"]))

    opp_lookup: Dict[str, Tuple[str, str, int]] = {}
    opp_best_raw: Dict[str, float] = {}
    for r in ROLES:
        player = opp_pools.get(r, {}).get("player", r)
        for p in opp_pools.get(r, {}).get("picks", []):
            cid = p.get("id", "")
            if cid not in champ_map:
                continue
            g_wr = champ_map[cid].get("global_wr", 0.51)
            est = _shrunk_wr(p["wr"], p["games"], g_wr)
            if cid not in opp_best_raw or est > opp_best_raw[cid]:
                opp_best_raw[cid] = est
                opp_lookup[cid] = (r, player, round(est * 100))

    return c9_lookup, opp_lookup


def compute_fearless_locked_map(
    previous_games: List[Dict[str, Any]],
    valid_ids: Optional[Set[str]] = None,
    side_filter: str = "BOTH",
) -> Dict[str, str]:
    allowed = valid_ids if valid_ids is not None else set(CHAMP_BY_ID.keys())
    sanitized = _sanitize_previous_games(previous_games, allowed)
    locked_map: Dict[str, str] = {}
    for idx, g in enumerate(sanitized, start=1):
        g_tag = f"G{g.get('game', idx)}"
        if side_filter == "C9":
            seq = list(g.get("c9_picks", []))
        elif side_filter == "OPP":
            seq = list(g.get("opp_picks", []))
        else:
            seq = list(g.get("c9_picks", [])) + list(g.get("opp_picks", []))
        for cid in seq:
            if cid in allowed and cid not in locked_map:
                locked_map[cid] = g_tag
    return locked_map


def compute_fearless_locked(
    previous_games: List[Dict[str, Any]],
    valid_ids: Optional[Set[str]] = None,
) -> List[str]:
    return sorted(compute_fearless_locked_map(previous_games, valid_ids).keys())


def _assign_picks_to_roles(
    picked_ids: List[str],
    champ_map: Dict[str, Dict[str, Any]],
    team_pools: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, str]:
    valid = []
    seen: Set[str] = set()
    for cid in picked_ids:
        if cid in champ_map and cid not in seen:
            valid.append(cid)
            seen.add(cid)
        if len(valid) == 5:
            break
    if not valid:
        return {}

    pool_games: Dict[str, Dict[str, int]] = {}
    if team_pools:
        for r in ROLES:
            pool_games[r] = {
                p["id"]: int(p.get("games", 1))
                for p in (team_pools.get(r) or {}).get("picks", [])
                if p.get("id")
            }

    best_perm: Optional[Tuple[str, ...]] = None
    best_score = -1e9
    for perm in permutations(ROLES, len(valid)):
        sc = 0.0
        for cid, r in zip(valid, perm):
            c_roles = champ_map[cid].get("roles", ["MID"])
            pg = pool_games.get(r, {}).get(cid, 0)
            if pg > 0 and r in c_roles:
                sc += 110.0 + min(pg, 20) - (c_roles.index(r) * 3.0)
            elif pg > 0:
                sc += 85.0 + min(pg, 20)
            elif r in c_roles:
                sc += 60.0 - (c_roles.index(r) * 4.0)
            else:
                sc += 5.0
        if sc > best_score:
            best_score = sc
            best_perm = perm

    if not best_perm:
        return {}
    return {r: cid for cid, r in zip(valid, best_perm)}


def build_macro_scouting_brief(
    opponent_id: str,
    corpus: Optional[StlGridCorpus] = None,
) -> Dict[str, Any]:
    if corpus and corpus.available and opponent_id in corpus.teams:
        return corpus.build_live_scouting_brief(opponent_id)
    profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
    mm = profile.get("macro_metrics") or {}
    grub_pct = round(mm.get("voidgrub_rate_14m", 0.70) * 100)
    drake_pct = round(mm.get("first_drake_rate", 0.42) * 100)
    roam_pct = round(mm.get("bot_roam_before_8m", 0.68) * 100)
    ata_pct = round(mm.get("atakhan_contest_rate", 0.78) * 100)
    baron_gold = int(mm.get("baron_powerplay_gold", 2680))
    blue_pct = round(mm.get("blue_win_rate", 0.63) * 100)
    red_pct = round(mm.get("red_win_rate", 0.47) * 100)
    deep_pct = round(mm.get("game4_5_win_rate", 0.38) * 100)
    return {
        "source": "pro_snapshot_fallback",
        "opponent_id": profile["id"],
        "opponent_name": profile["name"],
        "matches_analyzed": profile["matches_analyzed"],
        "telemetry_games": profile["matches_analyzed"],
        "headline_bullets": [
            {
                "label": "Early River & Objectives",
                "detail": f"14m Voidgrub control {grub_pct}% vs 1st Drake {drake_pct}% • Support roam before 8:00 in {roam_pct}% of games.",
            },
            {
                "label": "Cloud9 Kia Counter-Call",
                "detail": (
                    "Contest 6:00 top river with Mid/Jungle push or trade early bot plates and 1st Drake."
                    if grub_pct >= drake_pct + 10
                    else "Establish early bot-river vision to block Drake stacking and take free Voidgrubs."
                ),
            },
            {
                "label": "Mid-Game Objective Habits",
                "detail": f"20:00 river objective contest rate {ata_pct}% • Average Baron power-play +{baron_gold} gold.",
            },
            {
                "label": "Side Split & Bo5 Stamina",
                "detail": f"Blue side {blue_pct}% vs Red side {red_pct}% • Games 4–5 Fearless win rate drops to {deep_pct}%.",
            },
        ],
    }


def _plan_upcoming_match_alloc(
    m_num: int,
    burned_c9: Set[str],
    burned_opp: Set[str],
    champ_map: Dict[str, Dict[str, Any]],
    all_champs: List[Dict[str, Any]],
    c9_pools: Dict[str, Dict[str, Any]],
    opp_pools: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """Deterministically plan 5 C9 picks, 5 C9 target bans, and 5 expected Opponent picks for match `m_num`."""
    sorted_meta = sorted(all_champs, key=lambda c: (-c.get("global_wr", 0.51), c["id"]))

    role_vuln: List[Tuple[int, float, str]] = []
    for r in ROLES:
        rem_sa = [
            p for p in opp_pools[r]["picks"]
            if p["tier"] in ("S", "A") and p["id"] not in burned_opp and p["id"] in champ_map
        ]
        top_wr = rem_sa[0]["wr"] if rem_sa else opp_pools[r]["drop_off_wr"]
        role_vuln.append((len(rem_sa), -top_wr, r))
    role_vuln.sort()
    choke_role = role_vuln[0][2]
    choke_player = opp_pools[choke_role]["player"]

    # 1. Select 5 optimal non-overlapping Cloud9 Kia picks first (allowing high-value steals!)
    match_picks: List[Dict[str, Any]] = []
    match_pick_ids: Set[str] = set()
    opp_sa_all = {
        p["id"]
        for r in ROLES
        for p in opp_pools[r]["picks"]
        if p["tier"] in ("S", "A") and p["id"] not in burned_opp
    }

    for r in ROLES:
        c9_r = c9_pools[r]
        best_choice: Optional[Tuple[float, str, int]] = None
        candidates = [dict(p, primary=True) for p in c9_r.get("picks", [])]
        known = {p["id"] for p in candidates}
        for c in sorted_meta:
            if r in c["roles"] and c["id"] not in known:
                candidates.append(
                    {
                        "id": c["id"],
                        "games": 2,
                        "wr": c.get("global_wr", 0.51),
                        "tier": "B",
                        "primary": c["roles"][0] == r,
                    }
                )

        for p in candidates:
            cid = p["id"]
            if cid in burned_c9 or cid in match_pick_ids or cid not in champ_map:
                continue
            g_wr = champ_map[cid].get("global_wr", 0.51)
            est_wr = _shrunk_wr(p["wr"], p["games"], g_wr)
            steal_boost = 0.06 if cid in opp_sa_all else 0.0
            role_fit = 0.0 if p.get("primary", True) else -0.018
            val = est_wr + steal_boost + role_fit
            if best_choice is None or val > best_choice[0]:
                best_choice = (val, cid, round(est_wr * 100))

        if best_choice:
            _, cid, wr_pct = best_choice
            match_pick_ids.add(cid)
            match_picks.append(
                {
                    "id": cid,
                    "name": champ_map[cid]["name"],
                    "role": r,
                    "player": c9_r["player"],
                    "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
                    "wr_pct": wr_pct,
                }
            )

    # 2. Select 5 optimal target bans (never banning Cloud9's planned 5 picks!)
    ban_pool: List[Tuple[float, str, str, int]] = []
    for r in ROLES:
        rem = [
            p for p in opp_pools[r]["picks"]
            if p["id"] not in burned_opp and p["id"] not in match_pick_ids and p["id"] in champ_map
        ]
        sa_cnt = sum(1 for p in rem if p["tier"] in ("S", "A"))
        for p in rem:
            g_wr = champ_map[p["id"]].get("global_wr", 0.51)
            est_wr = _shrunk_wr(p["wr"], p["games"], g_wr)
            choke_boost = 0.14 if (r == choke_role and sa_cnt <= 2) else (0.08 if sa_cnt == 1 else 0.0)
            ban_pool.append((est_wr + choke_boost, p["id"], r, round(est_wr * 100)))
    ban_pool.sort(reverse=True)

    match_bans: List[Dict[str, Any]] = []
    match_ban_ids: Set[str] = set()
    for _, cid, r, wr_pct in ban_pool:
        if cid not in match_ban_ids and cid not in match_pick_ids:
            match_bans.append(
                {
                    "id": cid,
                    "name": champ_map[cid]["name"],
                    "role": r,
                    "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
                    "wr_pct": wr_pct,
                }
            )
            match_ban_ids.add(cid)
        if len(match_bans) == 5:
            break

    if len(match_bans) < 5:
        for c in sorted_meta:
            cid = c["id"]
            if cid not in burned_opp and cid not in match_pick_ids and cid not in match_ban_ids:
                match_bans.append(
                    {
                        "id": cid,
                        "name": c["name"],
                        "role": c["roles"][0],
                        "icon": c.get("icon", champ_icon_url(cid)),
                        "wr_pct": round(c.get("global_wr", 0.51) * 100),
                    }
                )
                match_ban_ids.add(cid)
            if len(match_bans) == 5:
                break

    # 3. Simulate Opponent's 5 expected picks (with fallback so all 5 roles lock cleanly)
    sim_opp_list: List[str] = []
    sim_opp_ids: Set[str] = set()
    for r in ROLES:
        chosen_opp: Optional[str] = None
        for p in opp_pools[r]["picks"]:
            cid = p["id"]
            if (
                cid in champ_map
                and cid not in burned_opp
                and cid not in match_ban_ids
                and cid not in match_pick_ids
                and cid not in sim_opp_ids
            ):
                chosen_opp = cid
                break
        if not chosen_opp:
            for c in sorted_meta:
                cid = c["id"]
                if (
                    r in c["roles"]
                    and cid not in burned_opp
                    and cid not in match_ban_ids
                    and cid not in match_pick_ids
                    and cid not in sim_opp_ids
                ):
                    chosen_opp = cid
                    break
        if chosen_opp:
            sim_opp_ids.add(chosen_opp)
            sim_opp_list.append(chosen_opp)

    return {
        "choke_role": choke_role,
        "choke_player": choke_player,
        "match_picks": match_picks,
        "match_pick_ids": match_pick_ids,
        "match_bans": match_bans,
        "match_ban_ids": match_ban_ids,
        "sim_opp_list": sim_opp_list,
        "sim_opp_ids": sim_opp_ids,
    }


def _synthesize_prior_games(
    clean_prev: List[Dict[str, Any]],
    target_prev_count: int,
    champ_map: Dict[str, Dict[str, Any]],
    all_champs: List[Dict[str, Any]],
    c9_pools: Dict[str, Dict[str, Any]],
    opp_pools: Dict[str, Dict[str, Any]],
    is_soft: bool,
) -> List[Dict[str, Any]]:
    """Deterministically fill any skipped intermediate games so `len(result) == target_prev_count`."""
    out = [dict(g, game=idx + 1) for idx, g in enumerate(clean_prev[:target_prev_count])]
    if len(out) >= target_prev_count:
        return out

    burned_c9: Set[str] = set()
    burned_opp: Set[str] = set()
    for g in out:
        c9_p = [cid for cid in g.get("c9_picks", []) if cid in champ_map]
        opp_p = [cid for cid in g.get("opp_picks", []) if cid in champ_map]
        if is_soft:
            burned_c9.update(c9_p)
            burned_opp.update(opp_p)
        else:
            burned_c9.update(c9_p + opp_p)
            burned_opp.update(c9_p + opp_p)

    for m_num in range(len(out) + 1, target_prev_count + 1):
        alloc = _plan_upcoming_match_alloc(
            m_num=m_num,
            burned_c9=burned_c9,
            burned_opp=burned_opp,
            champ_map=champ_map,
            all_champs=all_champs,
            c9_pools=c9_pools,
            opp_pools=opp_pools,
        )
        c9_p = [p["id"] for p in alloc["match_picks"]]
        opp_p = alloc["sim_opp_list"]
        c9_b = [b["id"] for b in alloc["match_bans"]]
        if is_soft:
            burned_c9.update(c9_p)
            burned_opp.update(opp_p)
        else:
            burned_c9.update(c9_p + opp_p)
            burned_opp.update(c9_p + opp_p)
        out.append(
            {
                "game": m_num,
                "synthesized": True,
                "c9_picks": c9_p,
                "opp_picks": opp_p,
                "c9_bans": c9_b,
                "bans": c9_b,
            }
        )
    return out


def _build_series_roadmap(
    total_matches: int,
    previous_games: List[Dict[str, Any]],
    current_game_num: int,
    champ_map: Dict[str, Dict[str, Any]],
    all_champs: List[Dict[str, Any]],
    c9_pools: Dict[str, Dict[str, Any]],
    opp_pools: Dict[str, Dict[str, Any]],
    is_soft: bool = False,
    live_current_suggestion: Optional[Dict[str, Any]] = None,
    current_opp_picks: Optional[List[str]] = None,
    current_in_game_used: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    """Generate a non-overlapping Bo3 (3-match) or Bo5 (5-match) Fearless Pick/Ban plan synced with current match."""
    roadmap: List[Dict[str, Any]] = []
    burned_c9: Set[str] = set()
    burned_opp: Set[str] = set()
    c9_lookup, opp_lookup = _build_comfort_and_threat_lookups(c9_pools, opp_pools, champ_map)
    sorted_meta = sorted(all_champs, key=lambda c: (-c.get("global_wr", 0.51), c["id"]))

    # 1. Include already-completed games in the series so locks carry forward accurately
    for idx in range(min(len(previous_games), total_matches)):
        g = previous_games[idx]
        m_num = idx + 1
        locked_before_completed = len(burned_c9)
        c9_p = [cid for cid in g.get("c9_picks", []) if cid in champ_map]
        opp_p = [cid for cid in g.get("opp_picks", []) if cid in champ_map]
        raw_c9_bans = [cid for cid in g.get("c9_bans", []) if cid in champ_map]
        raw_all_bans = [cid for cid in g.get("bans", []) if cid in champ_map]

        comp_ban_ids: List[str] = []
        picked_in_match = set(c9_p + opp_p)
        for cid in raw_c9_bans + raw_all_bans:
            if cid not in comp_ban_ids and cid not in picked_in_match:
                comp_ban_ids.append(cid)
            if len(comp_ban_ids) == 5:
                break
        if len(comp_ban_ids) < 5:
            threat_fallback = sorted(
                (cid for cid in opp_lookup if cid not in picked_in_match and cid not in burned_opp),
                key=lambda cid: -opp_lookup[cid][2],
            )
            for cid in threat_fallback:
                if cid not in comp_ban_ids:
                    comp_ban_ids.append(cid)
                if len(comp_ban_ids) == 5:
                    break
        if len(comp_ban_ids) < 5:
            for c in sorted_meta:
                cid = c["id"]
                if cid not in picked_in_match and cid not in comp_ban_ids:
                    comp_ban_ids.append(cid)
                if len(comp_ban_ids) == 5:
                    break

        if is_soft:
            burned_c9.update(c9_p)
            burned_opp.update(opp_p)
        else:
            burned_c9.update(c9_p + opp_p)
            burned_opp.update(c9_p + opp_p)

        c9_comp_roles = _assign_picks_to_roles(c9_p[:5], champ_map, c9_pools)
        ordered_comp_picks = [
            (r, c9_comp_roles[r]) for r in ROLES if r in c9_comp_roles
        ]
        rem_phrase = _remaining_matches_phrase(m_num, total_matches)
        comp_deny_goal = (
            f"Locked out picks from returning in {rem_phrase}."
            if rem_phrase
            else "Series decider completed."
        )
        comp_headline = (
            f"Match {m_num} Projected Prior — {'5/Team' if is_soft else '10'} Champions Locked"
            if g.get("synthesized")
            else f"Match {m_num} Completed — {'5/Team' if is_soft else '10'} Champions Locked"
        )
        roadmap.append(
            {
                "match_number": m_num,
                "status": "COMPLETED",
                "synthesized": bool(g.get("synthesized")),
                "locked_before": locked_before_completed,
                "projected_wr": 55,
                "headline": comp_headline,
                "deny_goal": comp_deny_goal,
                "bans": [
                    {
                        "id": cid,
                        "name": champ_map[cid]["name"],
                        "role": opp_lookup[cid][0] if cid in opp_lookup else champ_map[cid]["roles"][0],
                        "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
                        "wr_pct": opp_lookup[cid][2]
                        if cid in opp_lookup
                        else round(champ_map[cid].get("global_wr", 0.52) * 100),
                    }
                    for cid in comp_ban_ids[:5]
                ],
                "picks": [
                    {
                        "id": cid,
                        "name": champ_map[cid]["name"],
                        "role": r,
                        "player": c9_pools[r]["player"],
                        "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
                        "wr_pct": round(c9_lookup[cid][1] * 100)
                        if cid in c9_lookup
                        else round(champ_map[cid].get("global_wr", 0.54) * 100),
                    }
                    for r, cid in ordered_comp_picks
                ],
            }
        )

    # 2. Plan every remaining match (from current_game_num up to total_matches) without reusing burned champions
    stage_themes = [
        "Steal Shared High-WR Flexes & Probe Shallowest Role",
        "Pinch Depleted Comfort Pool & Deploy Dive Core",
        "Series Decider: Full Role Starvation & Pocket Counters",
        "Deep Fearless Squeeze: Punish Off-Comfort Fallbacks",
        "Game 5 Ultimate Lockout: Reserve High-WR Scaling Core",
    ]

    for m_num in range(len(roadmap) + 1, total_matches + 1):
        locked_before = len(burned_c9)

        # Sync Current Active Match 1-for-1 with Live AI Suggestion (based on current bans & picks on board)
        if m_num == current_game_num and live_current_suggestion:
            cur_lineup = live_current_suggestion.get("lineup") or []
            cur_bans = live_current_suggestion.get("bans") or []
            match_picks = [
                {
                    "id": s["id"],
                    "name": s["name"],
                    "role": s["role"],
                    "player": s["player"],
                    "icon": s["icon"],
                    "wr_pct": s["wr_pct"],
                    "locked": bool(s.get("locked")),
                }
                for s in cur_lineup
                if s.get("id") in champ_map
            ]
            match_pick_ids = {p["id"] for p in match_picks}
            match_bans = [
                {
                    "id": b["id"],
                    "name": b["name"],
                    "role": b["role"],
                    "icon": b["icon"],
                    "wr_pct": b["wr_pct"],
                    "locked": bool(b.get("locked")),
                }
                for b in cur_bans[:5]
                if b.get("id") in champ_map
            ]
            match_ban_ids = {b["id"] for b in match_bans}

            sim_opp_ids = {cid for cid in (current_opp_picks or []) if cid in champ_map}
            opp_filled_now = set(_assign_picks_to_roles(list(sim_opp_ids), champ_map, opp_pools).keys())
            blocked_now = set(current_in_game_used or set()) | match_pick_ids | match_ban_ids

            for r in ROLES:
                if r in opp_filled_now:
                    continue
                picked_for_r = False
                for p in opp_pools[r]["picks"]:
                    cid = p["id"]
                    if cid not in burned_opp and cid not in blocked_now and cid not in sim_opp_ids and cid in champ_map:
                        sim_opp_ids.add(cid)
                        picked_for_r = True
                        break
                if not picked_for_r:
                    for c in sorted_meta:
                        cid = c["id"]
                        if r in c["roles"] and cid not in burned_opp and cid not in blocked_now and cid not in sim_opp_ids:
                            sim_opp_ids.add(cid)
                            break

            if is_soft:
                burned_c9.update(match_pick_ids)
                burned_opp.update(sim_opp_ids)
            else:
                burned_c9.update(match_pick_ids | sim_opp_ids)
                burned_opp.update(match_pick_ids | sim_opp_ids)

            locked_cnt = sum(1 for p in match_picks if p["locked"])
            rem_phrase = _remaining_matches_phrase(m_num, total_matches)
            roadmap.append(
                {
                    "match_number": m_num,
                    "status": "CURRENT",
                    "synced_live": True,
                    "locked_before": locked_before,
                    "projected_wr": int(live_current_suggestion.get("full_line_wr", 56)),
                    "headline": f"Match {m_num}: Live Synced AI Suggestion",
                    "deny_goal": (
                        f"Synced with current match board ({locked_cnt}/5 C9 picks locked; carries locks into {rem_phrase})."
                        if rem_phrase
                        else f"Synced with current decider board ({locked_cnt}/5 C9 picks locked)."
                    ),
                    "bans": match_bans,
                    "all_bans": match_bans,
                    "picks": match_picks,
                }
            )
            continue

        alloc = _plan_upcoming_match_alloc(
            m_num=m_num,
            burned_c9=burned_c9,
            burned_opp=burned_opp,
            champ_map=champ_map,
            all_champs=all_champs,
            c9_pools=c9_pools,
            opp_pools=opp_pools,
        )
        choke_role = alloc["choke_role"]
        choke_player = alloc["choke_player"]
        match_picks = alloc["match_picks"]
        match_pick_ids = alloc["match_pick_ids"]
        match_bans = alloc["match_bans"]
        match_ban_ids = alloc["match_ban_ids"]
        sim_opp_ids = alloc["sim_opp_ids"]

        if is_soft:
            burned_c9.update(match_pick_ids)
            burned_opp.update(sim_opp_ids)
        else:
            burned_c9.update(match_pick_ids | sim_opp_ids)
            burned_opp.update(match_pick_ids | sim_opp_ids)

        avg_pick_wr = sum(x["wr_pct"] for x in match_picks) / max(1, len(match_picks))
        starvation_bonus = min(8, (m_num - 1) * 2)
        proj_wr = min(74, max(53, round(avg_pick_wr * 0.55 + 24 + starvation_bonus)))

        rem_after = sum(
            1 for p in opp_pools[choke_role]["picks"]
            if p["tier"] in ("S", "A") and p["id"] not in burned_opp and p["id"] not in match_ban_ids
        )
        roadmap.append(
            {
                "match_number": m_num,
                "status": "CURRENT" if m_num == current_game_num else "UPCOMING",
                "locked_before": locked_before,
                "projected_wr": proj_wr,
                "headline": f"Match {m_num}: {stage_themes[min(m_num - 1, len(stage_themes) - 1)]}",
                "deny_goal": (
                    f"Target {choke_player} ({choke_role}) — leaves {rem_after} S/A comfort picks "
                    f"({round(opp_pools[choke_role]['drop_off_wr']*100)}% fallback WR)."
                ),
                "bans": match_bans,
                "all_bans": match_bans,
                "picks": match_picks,
            }
        )

    return roadmap


def analyze_fearless_draft(
    opponent_id: str,
    previous_games: List[Dict[str, Any]],
    current_bans: Optional[List[str]] = None,
    c9_picks: Optional[List[str]] = None,
    opp_picks: Optional[List[str]] = None,
    c9_side: str = "BLUE",
    draft_actions: Optional[List[Dict[str, str]]] = None,
    series_format: str = "BO5",
    fearless_mode: str = "HARD",
    corpus: Optional[StlGridCorpus] = None,
    game_number: Optional[int] = None,
) -> Dict[str, Any]:
    """Full 20-turn Blueprint B simulator + Highest-WR Opening Advice + Denial Playbook + Bo3/Bo5 Plan."""
    use_stl = bool(corpus and corpus.available and opponent_id in corpus.teams)
    if use_stl and corpus is not None:
        champ_map = corpus.champ_by_slug
        all_champs = corpus.champions
        opp_pools = corpus.get_active_roster_pools(opponent_id)
        c9_pools = corpus.get_active_roster_pools(C9_TEAM_ID)
        opp_name = corpus.teams[opponent_id]["name"]
    else:
        champ_map = CHAMP_BY_ID
        all_champs = CHAMPIONS
        profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
        opp_pools = profile["player_pools"]
        opp_name = profile.get("raw_name", profile["name"])
        c9_pools = {
            r: {
                "player": C9_ROSTER_COMFORT[r]["player"],
                "picks": [
                    {"id": cid, "games": 8 - i, "wr": round(0.73 - i * 0.03, 2), "tier": "S" if i < 2 else "A"}
                    for i, cid in enumerate(C9_ROSTER_COMFORT[r]["champs"])
                ],
                "drop_off_wr": 0.42,
            }
            for r in ROLES
        }

    total_matches = 3 if str(series_format).upper() == "BO3" else 5
    is_soft = str(fearless_mode).upper() == "SOFT"
    mode_label = "SOFT" if is_soft else "HARD"

    c9_side_up = "RED" if str(c9_side).upper() == "RED" else "BLUE"
    opp_side_up = "BLUE" if c9_side_up == "RED" else "RED"

    valid_set = set(champ_map.keys())
    clean_prev = _sanitize_previous_games(previous_games, valid_set)[: total_matches - 1]

    req_game_num = _parse_optional_game_number(game_number, total_matches)

    if req_game_num is not None:
        target_prev_len = req_game_num - 1
        if len(clean_prev) > target_prev_len:
            trimmed_prev_games = clean_prev[:target_prev_len]
        elif len(clean_prev) < target_prev_len:
            trimmed_prev_games = _synthesize_prior_games(
                clean_prev=clean_prev,
                target_prev_count=target_prev_len,
                champ_map=champ_map,
                all_champs=all_champs,
                c9_pools=c9_pools,
                opp_pools=opp_pools,
                is_soft=is_soft,
            )
        else:
            trimmed_prev_games = clean_prev
    else:
        trimmed_prev_games = clean_prev

    mutual_locked_map = compute_fearless_locked_map(trimmed_prev_games, valid_set, "BOTH")
    c9_only_map = compute_fearless_locked_map(trimmed_prev_games, valid_set, "C9")
    opp_only_map = compute_fearless_locked_map(trimmed_prev_games, valid_set, "OPP")

    c9_fearless_locked = set(c9_only_map.keys()) if is_soft else set(mutual_locked_map.keys())
    opp_fearless_locked = set(opp_only_map.keys()) if is_soft else set(mutual_locked_map.keys())

    blue_bans: List[str] = []
    red_bans: List[str] = []
    blue_picks: List[str] = []
    red_picks: List[str] = []
    valid_draft_actions: List[Dict[str, str]] = []

    if draft_actions is not None:
        seen_in_draft: Set[str] = set()
        valid_idx = 0
        iter_actions = draft_actions if isinstance(draft_actions, (list, tuple)) else []
        for act in iter_actions:
            if valid_idx >= 20 or not isinstance(act, dict):
                continue
            cid = str(act.get("champ_id", ""))
            if not cid or cid not in champ_map or cid in seen_in_draft:
                continue
            side, kind, _ = PRO_DRAFT_SEQUENCE[valid_idx]
            act_side = str(act.get("side") or "").upper()
            act_kind = str(act.get("action") or "").upper()
            if (act_side and act_side != side) or (act_kind and act_kind != kind):
                break
            actor_is_c9 = side == c9_side_up
            if kind == "PICK":
                locked_for_turn = c9_fearless_locked if actor_is_c9 else opp_fearless_locked
            else:
                locked_for_turn = opp_fearless_locked if actor_is_c9 else c9_fearless_locked
            if cid in locked_for_turn:
                continue
            seen_in_draft.add(cid)
            valid_idx += 1
            valid_draft_actions.append({"side": side, "action": kind, "champ_id": cid})
            if kind == "BAN":
                (blue_bans if side == "BLUE" else red_bans).append(cid)
            else:
                (blue_picks if side == "BLUE" else red_picks).append(cid)
        turn_index = valid_idx
        c9_picks_list = blue_picks if c9_side_up == "BLUE" else red_picks
        opp_picks_list = red_picks if c9_side_up == "BLUE" else blue_picks
        all_bans = blue_bans + red_bans
    else:
        seen_legacy: Set[str] = set()
        c9_picks_list = []
        for cid in (c9_picks if isinstance(c9_picks, (list, tuple)) else []):
            if cid in valid_set and cid not in c9_fearless_locked and cid not in seen_legacy:
                c9_picks_list.append(cid)
                seen_legacy.add(cid)
        opp_picks_list = []
        for cid in (opp_picks if isinstance(opp_picks, (list, tuple)) else []):
            if cid in valid_set and cid not in opp_fearless_locked and cid not in seen_legacy:
                opp_picks_list.append(cid)
                seen_legacy.add(cid)
        all_bans = []
        for cid in (current_bans if isinstance(current_bans, (list, tuple)) else []):
            if cid in valid_set and cid not in seen_legacy:
                all_bans.append(cid)
                seen_legacy.add(cid)
        blue_picks = c9_picks_list if c9_side_up == "BLUE" else opp_picks_list
        red_picks = opp_picks_list if c9_side_up == "BLUE" else c9_picks_list
        blue_bans = all_bans[::2][:5]
        red_bans = all_bans[1::2][:5]
        turn_index = min(len(all_bans) + len(c9_picks_list) + len(opp_picks_list), 20)

    in_game_used: Set[str] = set(all_bans) | set(c9_picks_list) | set(opp_picks_list)
    c9_unavailable: Set[str] = c9_fearless_locked | in_game_used
    opp_unavailable: Set[str] = opp_fearless_locked | in_game_used

    c9_role_assignment = _assign_picks_to_roles(c9_picks_list, champ_map, c9_pools)
    opp_role_assignment = _assign_picks_to_roles(opp_picks_list, champ_map, opp_pools)
    c9_filled_roles = set(c9_role_assignment.keys())
    opp_filled_roles = set(opp_role_assignment.keys())

    if turn_index < 20:
        t_side, t_action, t_phase = PRO_DRAFT_SEQUENCE[turn_index]
        t_actor = "C9" if t_side == c9_side_up else "OPPONENT"
        turn_info = {
            "index": turn_index,
            "step_number": turn_index + 1,
            "total_steps": 20,
            "complete": False,
            "side": t_side,
            "action": t_action,
            "phase": t_phase,
            "actor": t_actor,
            "team_name": "Cloud9 Kia" if t_actor == "C9" else opp_name,
        }
    else:
        turn_info = {
            "index": 20,
            "step_number": 20,
            "total_steps": 20,
            "complete": True,
            "side": "DONE",
            "action": "DONE",
            "phase": "Draft Complete",
            "actor": "NONE",
            "team_name": "Stage Ready",
        }

    if turn_info["action"] == "PICK":
        active_locked_map = c9_only_map if (is_soft and turn_info["actor"] == "C9") else (opp_only_map if is_soft else mutual_locked_map)
        unavailable = c9_unavailable if turn_info["actor"] == "C9" else opp_unavailable
    elif turn_info["action"] == "BAN":
        active_locked_map = opp_only_map if (is_soft and turn_info["actor"] == "C9") else (c9_only_map if is_soft else mutual_locked_map)
        unavailable = opp_unavailable if turn_info["actor"] == "C9" else c9_unavailable
    else:
        active_locked_map = c9_only_map if is_soft else mutual_locked_map
        unavailable = c9_unavailable

    fearless_locked = set(active_locked_map.keys())
    locked_map = active_locked_map

    # 1. Highest Win-Rate Opponent Bans & Pinch Detection
    pinch_alerts: List[Dict[str, Any]] = []
    ban_candidates: List[Dict[str, Any]] = []
    c9_comfort_lookup, opp_threat_lookup = _build_comfort_and_threat_lookups(c9_pools, opp_pools, champ_map)

    for role in ROLES:
        role_info = opp_pools[role]
        player_name = role_info["player"]
        remaining_comfort = [
            p for p in role_info["picks"]
            if p["id"] not in opp_unavailable and p["id"] in champ_map
        ]
        s_a_remaining = [p for p in remaining_comfort if p["tier"] in ("S", "A")]

        if role in opp_filled_roles:
            continue

        if len(s_a_remaining) == 0:
            pinch_alerts.append(
                {
                    "severity": "LOCKED_OUT",
                    "role": role,
                    "player": player_name,
                    "bullet": f"{player_name} ({role}) forced onto {round(role_info['drop_off_wr']*100)}% WR off-comfort pool!",
                }
            )
        elif len(s_a_remaining) == 1:
            last_pick = s_a_remaining[0]
            cname = champ_map[last_pick["id"]]["name"]
            pinch_alerts.append(
                {
                    "severity": "CRITICAL_PINCH",
                    "role": role,
                    "player": player_name,
                    "target_champ": last_pick["id"],
                    "bullet": f"Deny {cname} — {player_name} ({role}) drops to {round(role_info['drop_off_wr']*100)}% WR!",
                }
            )

        for p in remaining_comfort:
            champ = champ_map[p["id"]]
            g_wr = champ.get("global_wr", 0.51)
            est_opp_wr = _shrunk_wr(p["wr"], p["games"], g_wr)
            opp_wr_pct = round(est_opp_wr * 100)
            drop_pct = round(role_info["drop_off_wr"] * 100)
            wr_swing = max(3, round((est_opp_wr - role_info["drop_off_wr"]) * 32))

            is_last_pinch = len(s_a_remaining) == 1 and p["tier"] in ("S", "A")
            is_double_pinch = len(s_a_remaining) == 2 and p["tier"] in ("S", "A")
            pinch_bonus = 24.0 if is_last_pinch else (10.0 if is_double_pinch else 0.0)
            score = (est_opp_wr * 70.0) + (min(p["games"], 12) * 2.2) + pinch_bonus

            b1 = f"{player_name}: {opp_wr_pct}% Win Rate ({p['games']}G)"
            b2 = (
                f"Chokes {role} to {drop_pct}% WR (+{wr_swing}% C9 edge)"
                if is_last_pinch
                else f"Blocks +{wr_swing}% opponent win spike"
            )
            ban_candidates.append(
                {
                    "id": p["id"],
                    "name": champ["name"],
                    "role": role,
                    "player": player_name,
                    "wr_pct": opp_wr_pct,
                    "wr_swing": wr_swing,
                    "icon": champ.get("icon", champ_icon_url(p["id"])),
                    "splash": champ.get("splash", champ_splash_url(p["id"])),
                    "badge": f"{opp_wr_pct}% WR • PINCH" if is_last_pinch else f"{opp_wr_pct}% OPP WR",
                    "score": round(score, 1),
                    "bullets": [b1, b2],
                    "bullet": f"Ban {champ['name']} ({role}) — {b1}; {b2}.",
                }
            )

    if len(ban_candidates) < 12:
        for c in sorted(all_champs, key=lambda x: x.get("global_wr", 0.5), reverse=True):
            if c["id"] not in opp_unavailable and not any(b["id"] == c["id"] for b in ban_candidates):
                g_pct = round(c.get("global_wr", 0.52) * 100)
                ban_candidates.append(
                    {
                        "id": c["id"],
                        "name": c["name"],
                        "role": c["roles"][0],
                        "player": opp_name,
                        "wr_pct": g_pct,
                        "wr_swing": 4,
                        "icon": c.get("icon", champ_icon_url(c["id"])),
                        "splash": c.get("splash", champ_splash_url(c["id"])),
                        "badge": f"{g_pct}% META WR",
                        "score": float(g_pct),
                        "bullets": [f"{g_pct}% Pro Meta Win Rate", "Blocks late counter-pick"],
                        "bullet": f"Ban {c['name']} ({g_pct}% Meta WR).",
                    }
                )
            if len(ban_candidates) >= 12:
                break

    ban_candidates.sort(key=lambda x: x["score"], reverse=True)

    # 2. Highest Win-Rate Cloud9 Kia Picks + Opponent Denial Tags
    pick_candidates: List[Dict[str, Any]] = []
    c9_has_ap = any("ap" in champ_map[c].get("tags", []) for c in c9_picks_list if c in champ_map)
    c9_has_frontline = any("frontline" in champ_map[c].get("tags", []) for c in c9_picks_list if c in champ_map)

    for role in ROLES:
        if role in c9_filled_roles:
            continue
        c9_role = c9_pools.get(role, {})
        c9_player = c9_role.get("player", f"C9 {role}")
        role_pool = list(c9_role.get("picks", []))
        known_ids = {p["id"] for p in role_pool}
        for c in sorted(
            all_champs,
            key=lambda x: (x["roles"][0] != role, -x.get("global_wr", 0.51), x["id"]),
        ):
            if role in c["roles"] and c["id"] not in known_ids:
                role_pool.append({"id": c["id"], "games": 2, "wr": c.get("global_wr", 0.51), "tier": "B"})

        opp_role_picks = {
            op["id"]: op for op in opp_pools.get(role, {}).get("picks", []) if op["tier"] in ("S", "A")
        }

        avail_role_pool = [
            p for p in role_pool if p["id"] not in c9_unavailable and p["id"] in champ_map
        ]
        for rank_idx, p in enumerate(avail_role_pool[:16]):
            cid = p["id"]
            champ = champ_map[cid]
            g_wr = champ.get("global_wr", 0.51)
            est_c9_wr = _shrunk_wr(p["wr"], p["games"], g_wr)
            wr_pct = round(est_c9_wr * 100)

            score = (est_c9_wr * 76.0) + (min(p["games"], 10) * 1.8) - (rank_idx * 1.6)
            b1 = f"{c9_player}: {wr_pct}% Win Rate ({p['games']}G)"
            b2 = f"Highest-WR available {role} comfort"
            is_steal = cid in opp_role_picks and role not in opp_filled_roles
            badge = f"{wr_pct}% WR"

            ctr_hits = [
                champ_map[e]["name"]
                for e in opp_picks_list
                if e in champ.get("counters", []) and e in champ_map
            ]
            syn_hits = [
                champ_map[a]["name"]
                for a in c9_picks_list
                if a in champ.get("synergy", []) and a in champ_map
            ]

            if is_steal:
                opp_p_name = opp_pools[role]["player"]
                opp_p_wr = round(_shrunk_wr(opp_role_picks[cid]["wr"], opp_role_picks[cid]["games"], g_wr) * 100)
                score += 14.5
                b2 = f"Steals {opp_p_name}'s {opp_p_wr}% WR pick"
                badge = f"{wr_pct}% WR • STEAL"
            elif ctr_hits:
                score += 14.0
                b2 = f"Direct counter vs {ctr_hits[0]}"
                badge = f"{wr_pct}% WR • COUNTER"
            elif syn_hits:
                score += 11.0
                b2 = f"High-WR combo with {syn_hits[0]}"
                badge = f"{wr_pct}% WR • COMBO"
            elif not c9_has_frontline and "frontline" in champ.get("tags", []) and len(c9_picks_list) >= 2:
                score += 9.5
                b2 = "Completes frontline engage"
                badge = f"{wr_pct}% WR • TANK"
            elif not c9_has_ap and "ap" in champ.get("tags", []) and len(c9_picks_list) >= 2:
                score += 9.5
                b2 = "Balances magic damage threat"
                badge = f"{wr_pct}% WR • AP"

            pick_candidates.append(
                {
                    "id": cid,
                    "name": champ["name"],
                    "role": role,
                    "player": c9_player,
                    "wr_pct": wr_pct,
                    "is_steal": is_steal,
                    "icon": champ.get("icon", champ_icon_url(cid)),
                    "splash": champ.get("splash", champ_splash_url(cid)),
                    "badge": badge,
                    "score": round(score, 1),
                    "bullets": [b1, b2],
                    "bullet": f"Pick {champ['name']} ({wr_pct}% WR) — {b1}; {b2}.",
                }
            )

    pick_candidates.sort(key=lambda x: x["score"], reverse=True)
    top_picks: List[Dict[str, Any]] = []
    seen_roles: Set[str] = set()
    for cand in pick_candidates:
        if cand["role"] not in seen_roles:
            top_picks.append(cand)
            seen_roles.add(cand["role"])
        if len(top_picks) == 4:
            break
    if len(top_picks) < 4:
        for cand in pick_candidates:
            if not any(x["id"] == cand["id"] for x in top_picks):
                top_picks.append(cand)
            if len(top_picks) == 4:
                break

    # 3. Opponent Denial Playbook ("How to Keep Opponent From Picking the Right One")
    denial_playbook: List[Dict[str, Any]] = []

    # Recipe A: Shallowest Opponent Role Chokepoint
    unfilled_opp_roles = [r for r in ROLES if r not in opp_filled_roles]
    if unfilled_opp_roles:
        choke_rankings = []
        for r in unfilled_opp_roles:
            rem_sa = [
                p for p in opp_pools[r]["picks"]
                if p["tier"] in ("S", "A") and p["id"] not in opp_unavailable and p["id"] in champ_map
            ]
            choke_rankings.append((len(rem_sa), opp_pools[r]["drop_off_wr"], r, rem_sa))
        choke_rankings.sort(key=lambda x: (x[0], x[1]))
        cnt_sa, drop_wr, c_role, rem_sa = choke_rankings[0]
        c_player = opp_pools[c_role]["player"]
        targets = []
        for p in rem_sa[:2]:
            how = "STEAL" if p["id"] in c9_comfort_lookup and c_role not in c9_filled_roles else "BAN"
            targets.append(
                {
                    "id": p["id"],
                    "name": champ_map[p["id"]]["name"],
                    "icon": champ_map[p["id"]].get("icon", champ_icon_url(p["id"])),
                    "how": how,
                }
            )
        if targets:
            steps_txt = " + ".join(f"{t['how']} {t['name']}" for t in targets)
            denial_playbook.append(
                {
                    "tag": f"1. CHOKE {c_role} POOL",
                    "title": f"Starve {c_player} ({c_role})",
                    "targets": targets,
                    "summary": f"{steps_txt} — {c_player} drops to {round(drop_wr*100)}% WR off-comfort fallback.",
                }
            )
        else:
            denial_playbook.append(
                {
                    "tag": f"1. {c_role} LOCKED OUT",
                    "title": f"{c_player} Already Starved!",
                    "targets": [],
                    "summary": f"{c_player} has 0 S/A picks left ({round(drop_wr*100)}% WR) — focus bans on other lanes.",
                }
            )

    # Recipe B: Dual-Comfort Take & Deny (Don't waste a ban when C9 can pick it!)
    steal_picks = [p for p in pick_candidates if p.get("is_steal")]
    if steal_picks:
        sp = steal_picks[0]
        denial_playbook.append(
            {
                "tag": "2. STEAL & DENY",
                "title": f"First-Pick {sp['name']} (Save a Ban!)",
                "targets": [{"id": sp["id"], "name": sp["name"], "icon": sp["icon"], "how": "PICK"}],
                "summary": f"Gives {sp['player']} {sp['wr_pct']}% WR AND blocks {opp_name} for the rest of the series.",
            }
        )
    elif ban_candidates:
        bc = ban_candidates[0]
        denial_playbook.append(
            {
                "tag": "2. CUT #1 WIN SPIKE",
                "title": f"Hard-Ban {bc['name']} ({bc['wr_pct']}% WR)",
                "targets": [{"id": bc["id"], "name": bc["name"], "icon": bc["icon"], "how": "BAN"}],
                "summary": f"Removes {bc['player']}'s highest win-rate carry (+{bc['wr_swing']}% C9 win swing).",
            }
        )

    # Recipe C: Counter / Combo Breaker against Opponent's draft plan
    counter_cards = [p for p in pick_candidates if "COUNTER" in p["badge"]]
    if opp_picks_list and counter_cards:
        cc = counter_cards[0]
        denial_playbook.append(
            {
                "tag": "3. PUNISH LOCKED PICK",
                "title": f"Counter with {cc['name']} ({cc['wr_pct']}% WR)",
                "targets": [{"id": cc["id"], "name": cc["name"], "icon": cc["icon"], "how": "PICK"}],
                "summary": f"{cc['bullets'][1]} and shuts down {opp_name}'s engage window.",
            }
        )
    else:
        # Cut off their Jungle/Support engage engine (preferring a target not already featured in Recipe 2)
        already_featured = {t["id"] for dp in denial_playbook for t in dp.get("targets", [])}
        jgl_sup_bans = [b for b in ban_candidates if b["role"] in ("JGL", "SUP") and b["id"] not in already_featured]
        if not jgl_sup_bans:
            jgl_sup_bans = [b for b in ban_candidates if b["role"] in ("JGL", "SUP")]
        jb = jgl_sup_bans[0] if jgl_sup_bans else ban_candidates[min(1, len(ban_candidates) - 1)]
        denial_playbook.append(
            {
                "tag": "3. BREAK ENGAGE ENGINE",
                "title": f"Cut {jb['name']} ({jb['role']} Setup)",
                "targets": [{"id": jb["id"], "name": jb["name"], "icon": jb["icon"], "how": "BAN"}],
                "summary": f"Stops {jb['player']} ({jb['wr_pct']}% WR) from enabling {opp_name}'s mid/bot carries.",
            }
        )

    # 4. Live Projected Win Rate Meter
    proj_wr = 52.0 if c9_side_up == "BLUE" else 50.5
    # Factor in C9 locked picks
    for cid in c9_picks_list:
        if cid in c9_comfort_lookup:
            proj_wr += (c9_comfort_lookup[cid][1] - 0.50) * 26.0
        else:
            proj_wr += (champ_map.get(cid, {}).get("global_wr", 0.51) - 0.50) * 20.0
    # Factor in Opponent locked picks vs C9 counters
    for cid in opp_picks_list:
        opp_found_wr = 0.50
        for r in ROLES:
            for p in opp_pools[r]["picks"]:
                if p["id"] == cid:
                    opp_found_wr = _shrunk_wr(p["wr"], p["games"], champ_map.get(cid, {}).get("global_wr", 0.51))
        proj_wr -= (opp_found_wr - 0.50) * 22.0
    # Bonus for opponent roles pinched to 0 S/A picks
    for r in unfilled_opp_roles:
        rem_sa_n = sum(
            1 for p in opp_pools[r]["picks"]
            if p["tier"] in ("S", "A") and p["id"] not in opp_unavailable
        )
        if rem_sa_n == 0:
            proj_wr += 3.2
        elif rem_sa_n == 1:
            proj_wr += 1.4
    # Counter hits bonus
    for c9_cid in c9_picks_list:
        ctrs = champ_map.get(c9_cid, {}).get("counters", [])
        for op_cid in opp_picks_list:
            if op_cid in ctrs:
                proj_wr += 2.8

    projected_c9_wr = int(min(78, max(34, round(proj_wr))))
    wr_delta = projected_c9_wr - 50

    # 5. Opponent AI Auto-Response Move
    opponent_ai_move: Optional[Dict[str, Any]] = None
    if not turn_info["complete"] and turn_info["actor"] == "OPPONENT":
        if turn_info["action"] == "BAN":
            opp_ban_pool: List[Tuple[float, str, str, str]] = []
            for role in ROLES:
                if role in c9_filled_roles:
                    continue
                c9_r = c9_pools.get(role, {})
                c9_p = c9_r.get("player", role)
                for idx, p in enumerate(c9_r.get("picks", [])[:5]):
                    if p["id"] in c9_unavailable or p["id"] not in champ_map:
                        continue
                    est = _shrunk_wr(p["wr"], p["games"], champ_map[p["id"]].get("global_wr", 0.51))
                    sc = (est * 55.0) + (min(p["games"], 10) * 2.4) - idx * 2.0
                    opp_ban_pool.append((sc, p["id"], role, f"Respect-ban vs {c9_p}"))
            opp_ban_pool.sort(reverse=True)
            if opp_ban_pool:
                _, chosen_id, chosen_role, why = opp_ban_pool[0]
            else:
                fallback_c = next(c for c in all_champs if c["id"] not in unavailable)
                chosen_id, chosen_role, why = fallback_c["id"], fallback_c["roles"][0], "Meta ban"
            opponent_ai_move = {
                "side": opp_side_up,
                "action": "BAN",
                "champ_id": chosen_id,
                "name": champ_map[chosen_id]["name"],
                "role": chosen_role,
                "reason": why,
            }
        else:
            opp_pick_pool: List[Tuple[float, str, str, str]] = []
            for role in ROLES:
                if role in opp_filled_roles:
                    continue
                r_info = opp_pools[role]
                p_name = r_info["player"]
                rem = [p for p in r_info["picks"] if p["id"] not in opp_unavailable and p["id"] in champ_map]
                sa_rem = [p for p in rem if p["tier"] in ("S", "A")]
                urgency = 14.0 if len(sa_rem) == 1 else 0.0
                for idx, p in enumerate(rem[:6]):
                    est = _shrunk_wr(p["wr"], p["games"], champ_map[p["id"]].get("global_wr", 0.51))
                    sc = (est * 52.0) + (min(p["games"], 10) * 2.4) + urgency - idx * 2.5
                    opp_pick_pool.append((sc, p["id"], role, f"{p_name} comfort pick"))
                if not rem:
                    for c in all_champs:
                        if role in c["roles"] and c["id"] not in opp_unavailable:
                            opp_pick_pool.append((25.0, c["id"], role, f"{p_name} fallback {role}"))
                            break
            opp_pick_pool.sort(reverse=True)
            if opp_pick_pool:
                _, chosen_id, chosen_role, why = opp_pick_pool[0]
            else:
                fallback_c = next(c for c in all_champs if c["id"] not in unavailable)
                chosen_id, chosen_role, why = fallback_c["id"], fallback_c["roles"][0], "Flex pick"
            opponent_ai_move = {
                "side": opp_side_up,
                "action": "PICK",
                "champ_id": chosen_id,
                "name": champ_map[chosen_id]["name"],
                "role": chosen_role,
                "reason": why,
            }

    # 6. Structured 5v5 Player Slots
    c9_slots = []
    opp_slots = []
    for role in ROLES:
        c9_cid = c9_role_assignment.get(role)
        c9_ch = champ_map.get(c9_cid) if c9_cid else None
        c9_wr_slot = None
        if c9_cid:
            c9_wr_slot = round(
                (c9_comfort_lookup[c9_cid][1] if c9_cid in c9_comfort_lookup else champ_map[c9_cid].get("global_wr", 0.52)) * 100
            )
        c9_slots.append(
            {
                "role": role,
                "player": c9_pools[role]["player"],
                "picked": bool(c9_ch),
                "champ_id": c9_cid,
                "champ_name": c9_ch["name"] if c9_ch else None,
                "wr_pct": c9_wr_slot,
                "icon": c9_ch.get("icon", champ_icon_url(c9_cid)) if c9_ch and c9_cid else None,
                "splash": c9_ch.get("splash", champ_splash_url(c9_cid)) if c9_ch and c9_cid else None,
            }
        )

        opp_cid = opp_role_assignment.get(role)
        opp_ch = champ_map.get(opp_cid) if opp_cid else None
        opp_rem_sa = [
            p for p in opp_pools[role]["picks"]
            if p["tier"] in ("S", "A") and p["id"] not in opp_unavailable and p["id"] in champ_map
        ]
        pool_state = (
            "LOCKED" if opp_ch else ("PINCHED" if len(opp_rem_sa) <= 1 else ("THIN" if len(opp_rem_sa) == 2 else "DEEP"))
        )
        opp_slots.append(
            {
                "role": role,
                "player": opp_pools[role]["player"],
                "picked": bool(opp_ch),
                "champ_id": opp_cid,
                "champ_name": opp_ch["name"] if opp_ch else None,
                "icon": opp_ch.get("icon", champ_icon_url(opp_cid)) if opp_ch and opp_cid else None,
                "splash": opp_ch.get("splash", champ_splash_url(opp_cid)) if opp_ch and opp_cid else None,
                "remaining_sa": len(opp_rem_sa),
                "pool_state": pool_state,
                "top_threats": [
                    {
                        "id": p["id"],
                        "name": champ_map[p["id"]]["name"],
                        "icon": champ_map[p["id"]].get("icon", champ_icon_url(p["id"])),
                    }
                    for p in opp_rem_sa[:2]
                ],
            }
        )

    def _enrich_ban_list(ids: List[str]) -> List[Dict[str, str]]:
        return [
            {
                "id": cid,
                "name": champ_map[cid]["name"],
                "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
            }
            for cid in ids
            if cid in champ_map
        ]

    active_action = turn_info["action"]
    top_cards = ban_candidates[:3] if active_action == "BAN" else top_picks[:3]

    # 7. Dynamic AI Whole-Line Solver (Full 5-Role Team Comp + 5-Ban Line, auto-recalculated every pick/ban!)
    c9_own_bans_list = blue_bans if c9_side_up == "BLUE" else red_bans
    chosen_lineup_ids: Set[str] = set(c9_picks_list)
    whole_lineup_by_role: Dict[str, Dict[str, Any]] = {}

    line_has_ap = any("ap" in champ_map[c].get("tags", []) for c in chosen_lineup_ids if c in champ_map)
    line_has_frontline = any("frontline" in champ_map[c].get("tags", []) for c in chosen_lineup_ids if c in champ_map)

    # First lock in already-picked Cloud9 roles
    for role in ROLES:
        if role in c9_role_assignment:
            cid = c9_role_assignment[role]
            ch = champ_map[cid]
            wr_val = round(
                (c9_comfort_lookup[cid][1] if cid in c9_comfort_lookup else ch.get("global_wr", 0.52)) * 100
            )
            whole_lineup_by_role[role] = {
                "role": role,
                "player": c9_pools[role]["player"],
                "id": cid,
                "name": ch["name"],
                "icon": ch.get("icon", champ_icon_url(cid)),
                "wr_pct": wr_val,
                "locked": True,
                "tag": "LOCKED",
                "reason": "Locked in current match",
                "score": 999.0,
            }

    # Jointly solve all remaining unfilled Cloud9 roles (adapts automatically after every pick/ban!)
    unfilled_c9_roles = [r for r in ROLES if r not in whole_lineup_by_role]
    for idx_r, role in enumerate(unfilled_c9_roles):
        c9_r = c9_pools.get(role, {})
        c9_player = c9_r.get("player", f"C9 {role}")
        role_pool = list(c9_r.get("picks", []))
        known_ids = {p["id"] for p in role_pool}
        for c in sorted(
            all_champs,
            key=lambda x: (x["roles"][0] != role, -x.get("global_wr", 0.51), x["id"]),
        ):
            if role in c["roles"] and c["id"] not in known_ids:
                role_pool.append({"id": c["id"], "games": 2, "wr": c.get("global_wr", 0.51), "tier": "B"})

        opp_role_sa = {
            op["id"] for op in opp_pools.get(role, {}).get("picks", []) if op["tier"] in ("S", "A")
        }

        best_slot: Optional[Dict[str, Any]] = None
        roles_left_after = len(unfilled_c9_roles) - idx_r - 1

        avail_line_pool = [
            p
            for p in role_pool
            if p["id"] not in c9_unavailable and p["id"] not in chosen_lineup_ids and p["id"] in champ_map
        ]
        for rank_idx, p in enumerate(avail_line_pool[:16]):
            cid = p["id"]
            ch = champ_map[cid]
            g_wr = ch.get("global_wr", 0.51)
            est_wr = _shrunk_wr(p["wr"], p["games"], g_wr)
            wr_pct = round(est_wr * 100)
            sc = (est_wr * 78.0) + (min(p["games"], 10) * 1.8) - (rank_idx * 1.4)
            tag = f"{wr_pct}% WR"
            why = f"{c9_player} comfort ({wr_pct}% WR)"

            ctrs = [champ_map[e]["name"] for e in opp_picks_list if e in ch.get("counters", []) and e in champ_map]
            syns = [champ_map[a]["name"] for a in chosen_lineup_ids if a in ch.get("synergy", []) and a in champ_map]

            if cid in opp_role_sa and role not in opp_filled_roles:
                sc += 14.5
                tag = f"STEAL • {wr_pct}%"
                why = f"Steals {opp_pools[role]['player']}'s comfort"
            elif ctrs:
                sc += 14.0
                tag = f"COUNTER • {wr_pct}%"
                why = f"Counters {ctrs[0]}"
            elif syns:
                sc += 11.5
                tag = f"SYNERGY • {wr_pct}%"
                why = f"Combos with {syns[0]}"

            if not line_has_frontline and "frontline" in ch.get("tags", []):
                sc += 13.0 if roles_left_after <= 1 else 7.5
                if "STEAL" not in tag and "COUNTER" not in tag:
                    tag = f"TANK • {wr_pct}%"
                    why = "Completes frontline engage"
            if not line_has_ap and "ap" in ch.get("tags", []):
                sc += 13.0 if roles_left_after <= 1 else 7.5
                if "STEAL" not in tag and "COUNTER" not in tag:
                    tag = f"AP • {wr_pct}%"
                    why = "Adds needed magic damage"

            cand_obj = {
                "role": role,
                "player": c9_player,
                "id": cid,
                "name": ch["name"],
                "icon": ch.get("icon", champ_icon_url(cid)),
                "wr_pct": wr_pct,
                "locked": False,
                "tag": tag,
                "reason": why,
                "score": round(sc, 1),
            }
            if best_slot is None or cand_obj["score"] > best_slot["score"]:
                best_slot = cand_obj

        if best_slot:
            chosen_lineup_ids.add(best_slot["id"])
            ch_tags = champ_map[best_slot["id"]].get("tags", [])
            if "ap" in ch_tags:
                line_has_ap = True
            if "frontline" in ch_tags:
                line_has_frontline = True
            whole_lineup_by_role[role] = best_slot

    ordered_whole_lineup = [whole_lineup_by_role[r] for r in ROLES if r in whole_lineup_by_role]

    # Build Cloud9's Full 5-Ban Line (never banning a champion Cloud9's Whole Line plans to pick!)
    whole_ban_line: List[Dict[str, Any]] = []
    used_ban_ids: Set[str] = set()
    for b_cid in c9_own_bans_list[:5]:
        if b_cid in champ_map:
            b_ch = champ_map[b_cid]
            threat_info = opp_threat_lookup.get(b_cid)
            locked_ban_wr = (
                threat_info[2]
                if threat_info
                else round(b_ch.get("global_wr", 0.52) * 100)
            )
            locked_ban_role = threat_info[0] if threat_info else b_ch["roles"][0]
            locked_ban_reason = (
                f"Banned ({threat_info[1]} {locked_ban_wr}% WR)"
                if threat_info
                else "Banned"
            )
            whole_ban_line.append(
                {
                    "id": b_cid,
                    "name": b_ch["name"],
                    "role": locked_ban_role,
                    "icon": b_ch.get("icon", champ_icon_url(b_cid)),
                    "wr_pct": locked_ban_wr,
                    "locked": True,
                    "reason": locked_ban_reason,
                }
            )
            used_ban_ids.add(b_cid)

    for bc in ban_candidates:
        if len(whole_ban_line) >= 5:
            break
        if bc["id"] in chosen_lineup_ids or bc["id"] in used_ban_ids or bc["id"] in opp_unavailable:
            continue
        whole_ban_line.append(
            {
                "id": bc["id"],
                "name": bc["name"],
                "role": bc["role"],
                "icon": bc["icon"],
                "wr_pct": bc["wr_pct"],
                "locked": False,
                "reason": bc["bullets"][0],
            }
        )
        used_ban_ids.add(bc["id"])

    if len(whole_ban_line) < 5:
        for c in sorted(all_champs, key=lambda x: x.get("global_wr", 0.5), reverse=True):
            if len(whole_ban_line) >= 5:
                break
            if c["id"] not in opp_unavailable and c["id"] not in chosen_lineup_ids and c["id"] not in used_ban_ids:
                whole_ban_line.append(
                    {
                        "id": c["id"],
                        "name": c["name"],
                        "role": c["roles"][0],
                        "icon": c.get("icon", champ_icon_url(c["id"])),
                        "wr_pct": round(c.get("global_wr", 0.52) * 100),
                        "locked": False,
                        "reason": "High-WR flex deny",
                    }
                )
                used_ban_ids.add(c["id"])

    # Mark the single exact slot in the Whole Line to execute on THIS turn
    next_line_move: Optional[Dict[str, Any]] = None
    if not turn_info["complete"] and turn_info["actor"] == "C9":
        if turn_info["action"] == "BAN":
            nxt_b = next((b for b in whole_ban_line if not b["locked"]), None)
            if nxt_b:
                nxt_b["is_next_turn"] = True
                next_line_move = {
                    "action": "BAN",
                    "id": nxt_b["id"],
                    "name": nxt_b["name"],
                    "role": nxt_b["role"],
                    "icon": nxt_b["icon"],
                    "label": f"Ban {nxt_b['name']} ({nxt_b['wr_pct']}% Opp WR)",
                }
        else:
            unlocked_picks = [s for s in ordered_whole_lineup if not s["locked"]]
            if unlocked_picks:
                unlocked_picks.sort(key=lambda s: s["score"], reverse=True)
                nxt_p = unlocked_picks[0]
                nxt_p["is_next_turn"] = True
                next_line_move = {
                    "action": "PICK",
                    "id": nxt_p["id"],
                    "name": nxt_p["name"],
                    "role": nxt_p["role"],
                    "player": nxt_p["player"],
                    "icon": nxt_p["icon"],
                    "label": f"Pick {nxt_p['name']} for {nxt_p['player']} ({nxt_p['role']} • {nxt_p['wr_pct']}% WR)",
                }

    avg_line_wr = sum(s["wr_pct"] for s in ordered_whole_lineup) / max(1, len(ordered_whole_lineup))
    comp_bonus = (2.5 if line_has_frontline else 0.0) + (2.5 if line_has_ap else 0.0)
    full_line_wr = int(min(76, max(51, round(avg_line_wr * 0.65 + 21 + comp_bonus))))
    comp_traits: List[str] = []
    comp_traits.append("Frontline Engage Ready" if line_has_frontline else "Skirmish / Side-Lane Tempo")
    comp_traits.append("Balanced AP + AD Damage" if line_has_ap else "Physical Damage Focus")
    steal_cnt = sum(1 for s in ordered_whole_lineup if "STEAL" in s.get("tag", ""))
    if steal_cnt:
        comp_traits.append(f"Steals {steal_cnt} Opponent Comfort Pick{'s' if steal_cnt > 1 else ''}")
    else:
        comp_traits.append("Adapts Live After Every Pick/Ban")

    live_whole_line = {
        "full_line_wr": full_line_wr,
        "comp_traits": comp_traits,
        "lineup": ordered_whole_lineup,
        "bans": whole_ban_line,
        "next_move": next_line_move,
    }

    # Align the #1 single Best Move card with the live AI Suggestion next move (or Opponent expected move)
    if active_action == "BAN" and turn_info["actor"] == "C9":
        non_lineup_bans = [b for b in ban_candidates if b["id"] not in chosen_lineup_ids]
        if non_lineup_bans:
            top_cards = non_lineup_bans[:3]

    if turn_info["actor"] == "C9" and next_line_move:
        target_pool = ban_candidates if active_action == "BAN" else pick_candidates
        matched_best = next((c for c in target_pool if c["id"] == next_line_move["id"]), None)
        if not matched_best and next_line_move["id"] in champ_map:
            n_ch = champ_map[next_line_move["id"]]
            n_wr = round(n_ch.get("global_wr", 0.52) * 100)
            matched_best = {
                "id": next_line_move["id"],
                "name": n_ch["name"],
                "role": next_line_move["role"],
                "player": next_line_move.get("player", opp_name),
                "wr_pct": n_wr,
                "wr_swing": 4,
                "icon": n_ch.get("icon", champ_icon_url(next_line_move["id"])),
                "splash": n_ch.get("splash", champ_splash_url(next_line_move["id"])),
                "badge": f"{n_wr}% META WR" if active_action == "BAN" else f"{n_wr}% WR",
                "score": float(n_wr),
                "bullets": [f"{n_wr}% Pro Meta Win Rate", "Synced with AI Suggestion plan"],
                "bullet": next_line_move.get("label", n_ch["name"]),
            }
        if matched_best:
            top_cards = [matched_best] + [c for c in top_cards if c["id"] != matched_best["id"]]
            top_cards = top_cards[:3]
    elif turn_info["actor"] == "OPPONENT" and opponent_ai_move:
        om = opponent_ai_move
        o_ch = champ_map[om["champ_id"]]
        if om["action"] == "PICK" and om["champ_id"] in opp_threat_lookup:
            o_wr = opp_threat_lookup[om["champ_id"]][2]
        elif om["action"] == "BAN" and om["champ_id"] in c9_comfort_lookup:
            o_wr = round(c9_comfort_lookup[om["champ_id"]][1] * 100)
        else:
            o_wr = round(o_ch.get("global_wr", 0.52) * 100)
        opp_card = {
            "id": om["champ_id"],
            "name": om["name"],
            "role": om["role"],
            "player": opp_name,
            "actor": "OPPONENT",
            "wr_pct": o_wr,
            "wr_swing": 4,
            "icon": o_ch.get("icon", champ_icon_url(om["champ_id"])),
            "splash": o_ch.get("splash", champ_splash_url(om["champ_id"])),
            "badge": f"EXPECTED OPP {om['action']}",
            "score": float(o_wr),
            "bullets": [om["reason"], f"Expected {opp_name} {om['action'].lower()}"],
            "bullet": f"{opp_name} expected {om['action'].lower()}: {om['name']}.",
        }
        top_cards = [opp_card] + [c for c in top_cards if c["id"] != opp_card["id"]]
        top_cards = top_cards[:3]

    best_move = top_cards[0] if top_cards else None

    # 8. Multi-Match Bo3 / Bo5 Non-Overlapping Pick/Ban Series Roadmap (Live-Synced with Current Match AI Suggestion)
    current_game_num = len(trimmed_prev_games) + 1
    series_roadmap = _build_series_roadmap(
        total_matches=total_matches,
        previous_games=trimmed_prev_games,
        current_game_num=current_game_num,
        champ_map=champ_map,
        all_champs=all_champs,
        c9_pools=c9_pools,
        opp_pools=opp_pools,
        is_soft=is_soft,
        live_current_suggestion=live_whole_line,
        current_opp_picks=opp_picks_list,
        current_in_game_used=in_game_used,
    )

    post_summary: List[str] = []
    if turn_info["complete"]:
        post_summary.append(f"Projected Match Win Rate: Cloud9 Kia {projected_c9_wr}% vs {opp_name} {100 - projected_c9_wr}%.")
        pinched_roles = [
            s["player"] for s in opp_slots
            if not any(p["id"] == s["champ_id"] and p["tier"] in ("S", "A") for p in opp_pools[s["role"]]["picks"])
        ]
        if pinched_roles:
            post_summary.append(f"Denial Success: Forced {', '.join(pinched_roles[:2])} off high-WR S/A comfort picks.")
        else:
            post_summary.append("Comfort Clash: Execute early river vision around top-WR lanes.")
        fmt_label = "BO3" if total_matches == 3 else "BO5"
        new_locks_n = 5 if is_soft else 10
        if current_game_num < total_matches:
            post_summary.append(
                f"Next {fmt_label} Step: Advance to Match {current_game_num + 1} (+{new_locks_n} new Fearless locks)."
            )
        else:
            post_summary.append(f"{fmt_label} Decider Ready: Print stage card for final coach walkout.")

    c9_picks_set = set(c9_picks_list)
    opp_picks_set = set(opp_picks_list)
    bans_set = set(all_bans)

    return {
        "data_source": "official_stl_2026_zst" if use_stl else "pro_snapshot_fallback",
        "fearless_mode": mode_label,
        "c9_locked_count": len(c9_fearless_locked),
        "opp_locked_count": len(opp_fearless_locked),
        "series_format": "BO3" if total_matches == 3 else "BO5",
        "total_matches": total_matches,
        "opponent_name": opp_name,
        "game_number": current_game_num,
        "effective_previous_games": trimmed_prev_games,
        "valid_draft_actions": valid_draft_actions,
        "c9_side": c9_side_up,
        "opp_side": opp_side_up,
        "projected_c9_wr": projected_c9_wr,
        "wr_delta": f"+{wr_delta}%" if wr_delta >= 0 else f"{wr_delta}%",
        "turn": turn_info,
        "opponent_ai_move": opponent_ai_move,
        "best_move": best_move,
        "top_cards": top_cards,
        "live_whole_line": live_whole_line,
        "opening_advice": {
            "highest_wr_bans": ban_candidates[:4],
            "highest_wr_picks": top_picks[:4],
        },
        "denial_playbook": denial_playbook,
        "series_roadmap": series_roadmap,
        "c9_slots": c9_slots,
        "opp_slots": opp_slots,
        "blue_bans": _enrich_ban_list(blue_bans),
        "red_bans": _enrich_ban_list(red_bans),
        "fearless_locked_count": len(fearless_locked),
        "fearless_locked": [
            {
                "id": cid,
                "name": champ_map[cid]["name"],
                "roles": champ_map[cid]["roles"],
                "game_tag": locked_map[cid],
                "icon": champ_map[cid].get("icon", champ_icon_url(cid)),
            }
            for cid in sorted(fearless_locked)
        ],
        "unavailable_ids": sorted(unavailable),
        "pinch_alerts": pinch_alerts,
        "recommended_bans": ban_candidates[:3],
        "recommended_picks": top_picks,
        "post_summary": post_summary,
        "available_champions": [
            {
                "id": c["id"],
                "name": c["name"],
                "roles": c["roles"],
                "wr_pct": round(c.get("global_wr", 0.51) * 100),
                "icon": c.get("icon", champ_icon_url(c["id"])),
                "locked_fearless": c["id"] in fearless_locked,
                "locked_by_game": locked_map.get(c["id"]),
                "status": (
                    "FEARLESS_LOCKED"
                    if c["id"] in fearless_locked
                    else (
                        "BANNED"
                        if c["id"] in bans_set
                        else (
                            "PICKED_C9"
                            if c["id"] in c9_picks_set
                            else ("PICKED_OPP" if c["id"] in opp_picks_set else "AVAILABLE")
                        )
                    )
                ),
                "unavailable": c["id"] in unavailable,
            }
            for c in all_champs
        ],
    }


def _simulate_single_match(
    opponent_id: str,
    previous_games: List[Dict[str, Any]],
    c9_side: str,
    starting_actions: Optional[List[Dict[str, Any]]],
    series_format: str,
    fearless_mode: str,
    corpus: Optional[StlGridCorpus] = None,
    game_number: Optional[int] = None,
) -> Dict[str, Any]:
    """Auto-complete all remaining turns (up to 20) of a single Fearless Draft match."""
    actions: List[Dict[str, str]] = [
        {
            "side": str(a.get("side") or "").upper(),
            "action": str(a.get("action") or "").upper(),
            "champ_id": str(a.get("champ_id", "")),
        }
        for a in (starting_actions if isinstance(starting_actions, (list, tuple)) else [])
        if isinstance(a, dict) and a.get("champ_id")
    ]
    if actions:
        st0 = analyze_fearless_draft(
            opponent_id=opponent_id,
            previous_games=previous_games,
            c9_side=c9_side,
            draft_actions=actions,
            series_format=series_format,
            fearless_mode=fearless_mode,
            corpus=corpus,
            game_number=game_number,
        )
        actions = list(st0["valid_draft_actions"])
        if len(actions) >= 20:
            actions = []

    for _ in range(20):
        if len(actions) >= 20:
            break
        st = analyze_fearless_draft(
            opponent_id=opponent_id,
            previous_games=previous_games,
            c9_side=c9_side,
            draft_actions=actions,
            series_format=series_format,
            fearless_mode=fearless_mode,
            corpus=corpus,
            game_number=game_number,
        )
        actions = list(st["valid_draft_actions"])
        turn = st["turn"]
        if turn["complete"]:
            break
        unavail = set(st["unavailable_ids"])
        chosen_id: Optional[str] = None

        if turn["actor"] == "C9":
            nxt = (st.get("live_whole_line") or {}).get("next_move")
            if nxt and nxt.get("id") and nxt["id"] not in unavail:
                chosen_id = nxt["id"]
            if not chosen_id:
                chosen_id = next(
                    (c["id"] for c in (st.get("top_cards") or []) if c["id"] not in unavail),
                    None,
                )
        else:
            ai_mv = st.get("opponent_ai_move")
            if ai_mv and ai_mv.get("champ_id") and ai_mv["champ_id"] not in unavail:
                chosen_id = ai_mv["champ_id"]

        if not chosen_id:
            chosen_id = next(
                (c["id"] for c in st["available_champions"] if not c["unavailable"]),
                None,
            )
        if not chosen_id:
            break

        actions.append(
            {
                "side": turn["side"],
                "action": turn["action"],
                "champ_id": chosen_id,
            }
        )

    final_st = analyze_fearless_draft(
        opponent_id=opponent_id,
        previous_games=previous_games,
        c9_side=c9_side,
        draft_actions=actions,
        series_format=series_format,
        fearless_mode=fearless_mode,
        corpus=corpus,
        game_number=game_number,
    )
    actions = list(final_st["valid_draft_actions"])
    c9_picked = [s["champ_id"] for s in final_st["c9_slots"] if s.get("champ_id")]
    opp_picked = [s["champ_id"] for s in final_st["opp_slots"] if s.get("champ_id")]
    c9_bans = final_st["blue_bans"] if final_st["c9_side"] == "BLUE" else final_st["red_bans"]
    opp_bans = final_st["red_bans"] if final_st["c9_side"] == "BLUE" else final_st["blue_bans"]
    c9_ban_ids = [b["id"] for b in c9_bans]
    all_ban_ids = [b["id"] for b in (final_st["blue_bans"] + final_st["red_bans"])]

    return {
        "game_number": final_st["game_number"],
        "c9_side": final_st["c9_side"],
        "fearless_locked_count": final_st["fearless_locked_count"],
        "c9_locked_count": final_st["c9_locked_count"],
        "opp_locked_count": final_st["opp_locked_count"],
        "projected_c9_wr": final_st["projected_c9_wr"],
        "wr_delta": final_st["wr_delta"],
        "draft_actions": actions,
        "previous_games_before": list(final_st["effective_previous_games"]),
        "history_entry": {
            "game": final_st["game_number"],
            "c9_picks": c9_picked,
            "opp_picks": opp_picked,
            "c9_bans": c9_ban_ids,
            "bans": all_ban_ids,
        },
        "c9_slots": final_st["c9_slots"],
        "opp_slots": final_st["opp_slots"],
        "c9_bans": c9_bans,
        "opp_bans": opp_bans,
        "blue_bans": final_st["blue_bans"],
        "red_bans": final_st["red_bans"],
        "comp_traits": (final_st.get("live_whole_line") or {}).get("comp_traits", []),
        "post_summary": final_st["post_summary"],
        "final_state": final_st,
    }


def auto_simulate_draft_scope(
    opponent_id: str,
    previous_games: Optional[List[Dict[str, Any]]] = None,
    c9_side: str = "BLUE",
    draft_actions: Optional[List[Dict[str, str]]] = None,
    scope: str = "CURRENT",
    series_format: str = "BO5",
    fearless_mode: str = "HARD",
    corpus: Optional[StlGridCorpus] = None,
    game_number: Optional[int] = None,
) -> Dict[str, Any]:
    """Full-Auto AI Draft Simulator for CURRENT match (20 turns), BO3 (60 turns), or BO5 (100 turns)."""
    scope_up = str(scope or "CURRENT").upper()
    if scope_up not in ("CURRENT", "BO3", "BO5"):
        scope_up = "CURRENT"

    mode_up = "SOFT" if str(fearless_mode).upper() == "SOFT" else "HARD"
    side_up = "RED" if str(c9_side).upper() == "RED" else "BLUE"

    if scope_up == "CURRENT":
        eff_format = "BO3" if str(series_format).upper() == "BO3" else "BO5"
        max_prev = 2 if eff_format == "BO3" else 4
        use_stl_prev = bool(corpus and corpus.available and opponent_id in corpus.teams)
        valid_ids = (
            set(corpus.champ_by_slug.keys())
            if (use_stl_prev and corpus is not None)
            else set(CHAMP_BY_ID.keys())
        )
        prev_list = _sanitize_previous_games(previous_games, valid_ids)[:max_prev]
        match_rec = _simulate_single_match(
            opponent_id=opponent_id,
            previous_games=prev_list,
            c9_side=side_up,
            starting_actions=draft_actions,
            series_format=eff_format,
            fearless_mode=mode_up,
            corpus=corpus,
            game_number=game_number,
        )
        matches = [match_rec]
        completed_history = list(match_rec["previous_games_before"]) + [match_rec["history_entry"]]
    else:
        eff_format = scope_up
        total_games = 3 if eff_format == "BO3" else 5
        running_prev: List[Dict[str, Any]] = []
        matches = []
        for _ in range(total_games):
            match_rec = _simulate_single_match(
                opponent_id=opponent_id,
                previous_games=running_prev,
                c9_side=side_up,
                starting_actions=[],
                series_format=eff_format,
                fearless_mode=mode_up,
                corpus=corpus,
            )
            matches.append(match_rec)
            running_prev = running_prev + [match_rec["history_entry"]]
        completed_history = running_prev

    avg_wr = int(round(sum(m["projected_c9_wr"] for m in matches) / max(1, len(matches))))
    c9_favored = sum(1 for m in matches if m["projected_c9_wr"] >= 50)
    opp_name = matches[-1]["final_state"]["opponent_name"]
    unique_c9_picks = len({cid for m in matches for cid in m["history_entry"]["c9_picks"]})
    unique_total_picks = len(
        {
            cid
            for m in matches
            for cid in (m["history_entry"]["c9_picks"] + m["history_entry"]["opp_picks"])
        }
    )

    return {
        "scope": scope_up,
        "series_format": eff_format,
        "fearless_mode": mode_up,
        "c9_side": side_up,
        "opponent_name": opp_name,
        "matches_simulated": len(matches),
        "total_turns_simulated": sum(len(m["draft_actions"]) for m in matches),
        "average_c9_wr": avg_wr,
        "c9_favored_games": c9_favored,
        "unique_c9_picks": unique_c9_picks,
        "unique_total_picks": unique_total_picks,
        "matches": matches,
        "completed_history": completed_history,
        "final_state": matches[-1]["final_state"],
    }
