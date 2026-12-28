"""Blueprint B Engine: 20-Turn Pro Fearless Draft Simulator & Opponent AI.

All statistical scoring stays in Python; outputs structured portrait cards,
role-assigned 5v5 player slots, Fearless game-lock tags (G1..G4), and
realistic Opponent AI responses backed by 728 official 2025-2026 GRID series.
"""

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
    # Phase 1 Bans (1-6)
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    ("BLUE", "BAN", "Ban Phase 1"),
    ("RED", "BAN", "Ban Phase 1"),
    # Phase 1 Picks (7-12: B1, R1, R2, B2, B3, R3)
    ("BLUE", "PICK", "Pick Phase 1 • B1"),
    ("RED", "PICK", "Pick Phase 1 • R1"),
    ("RED", "PICK", "Pick Phase 1 • R2"),
    ("BLUE", "PICK", "Pick Phase 1 • B2"),
    ("BLUE", "PICK", "Pick Phase 1 • B3"),
    ("RED", "PICK", "Pick Phase 1 • R3"),
    # Phase 2 Bans (13-16: R, B, R, B)
    ("RED", "BAN", "Ban Phase 2"),
    ("BLUE", "BAN", "Ban Phase 2"),
    ("RED", "BAN", "Ban Phase 2"),
    ("BLUE", "BAN", "Ban Phase 2"),
    # Phase 2 Picks (17-20: R4, B4, B5, R5)
    ("RED", "PICK", "Pick Phase 2 • R4"),
    ("BLUE", "PICK", "Pick Phase 2 • B4"),
    ("BLUE", "PICK", "Pick Phase 2 • B5"),
    ("RED", "PICK", "Pick Phase 2 • R5"),
]


def compute_fearless_locked_map(
    previous_games: List[Dict[str, Any]],
    valid_ids: Optional[Set[str]] = None,
) -> Dict[str, str]:
    """Map each Fearless-locked champion slug -> game label ('G1', 'G2', ...)."""
    allowed = valid_ids if valid_ids is not None else set(CHAMP_BY_ID.keys())
    locked_map: Dict[str, str] = {}
    for idx, g in enumerate(previous_games, start=1):
        g_tag = f"G{g.get('game', idx)}"
        for cid in list(g.get("c9_picks", [])) + list(g.get("opp_picks", [])):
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
) -> Dict[str, str]:
    """Assign locked champions to distinct TOP/JGL/MID/BOT/SUP slots cleanly."""
    slot_to_cid: Dict[str, str] = {}
    # Assign single-role champions first, then flex champions
    ordered = sorted(
        [c for c in picked_ids if c in champ_map],
        key=lambda cid: len(champ_map[cid].get("roles", ["MID"])),
    )
    unplaced: List[str] = []
    for cid in ordered:
        placed = False
        for r in champ_map[cid].get("roles", ["MID"]):
            if r in ROLES and r not in slot_to_cid:
                slot_to_cid[r] = cid
                placed = True
                break
        if not placed:
            unplaced.append(cid)
    for cid in unplaced:
        for r in ROLES:
            if r not in slot_to_cid:
                slot_to_cid[r] = cid
                break
    return slot_to_cid


def build_macro_scouting_brief(
    opponent_id: str,
    corpus: Optional[StlGridCorpus] = None,
) -> Dict[str, Any]:
    if corpus and corpus.available and opponent_id in corpus.teams:
        return corpus.build_live_scouting_brief(opponent_id)
    profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
    return {
        "source": "pro_snapshot_fallback",
        "opponent_id": profile["id"],
        "opponent_name": profile["name"],
        "matches_analyzed": profile["matches_analyzed"],
        "telemetry_games": profile["matches_analyzed"],
        "headline_bullets": [
            {"label": "Early Map", "detail": "Prioritizes early top Voidgrubs over 1st Drake."},
            {"label": "Draft Focus", "detail": "Targets comfort engage Supports and Top tanks early."},
            {"label": "Mid-Game", "detail": "Forces river objective fights at 20:00."},
            {"label": "Bo5 Stamina", "detail": "Sharp drop-off in Games 4–5 under Fearless locks."},
        ],
    }


def analyze_fearless_draft(
    opponent_id: str,
    previous_games: List[Dict[str, Any]],
    current_bans: Optional[List[str]] = None,
    c9_picks: Optional[List[str]] = None,
    opp_picks: Optional[List[str]] = None,
    c9_side: str = "BLUE",
    draft_actions: Optional[List[Dict[str, str]]] = None,
    corpus: Optional[StlGridCorpus] = None,
) -> Dict[str, Any]:
    """Full 20-turn Blueprint B simulator state + AI Coach cards + Opponent AI move."""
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
                    {"id": cid, "games": 7 - i, "wr": round(0.72 - i * 0.03, 2), "tier": "S" if i < 2 else "A"}
                    for i, cid in enumerate(C9_ROSTER_COMFORT[r]["champs"])
                ],
                "drop_off_wr": 0.42,
            }
            for r in ROLES
        }

    c9_side_up = "RED" if str(c9_side).upper() == "RED" else "BLUE"
    opp_side_up = "BLUE" if c9_side_up == "RED" else "RED"

    locked_map = compute_fearless_locked_map(previous_games, set(champ_map.keys()))
    fearless_locked = set(locked_map.keys())

    # Derive Blue/Red bans & picks from structured 20-turn actions if provided
    blue_bans: List[str] = []
    red_bans: List[str] = []
    blue_picks: List[str] = []
    red_picks: List[str] = []

    if draft_actions is not None:
        for act in draft_actions[:20]:
            cid = act.get("champ_id", "")
            if not cid or cid not in champ_map:
                continue
            side = act.get("side", "BLUE").upper()
            kind = act.get("action", "BAN").upper()
            if kind == "BAN":
                (blue_bans if side == "BLUE" else red_bans).append(cid)
            else:
                (blue_picks if side == "BLUE" else red_picks).append(cid)
        turn_index = min(len(draft_actions), 20)
        c9_picks_list = blue_picks if c9_side_up == "BLUE" else red_picks
        opp_picks_list = red_picks if c9_side_up == "BLUE" else blue_picks
        all_bans = blue_bans + red_bans
    else:
        all_bans = list(current_bans or [])
        c9_picks_list = list(c9_picks or [])
        opp_picks_list = list(opp_picks or [])
        blue_picks = c9_picks_list if c9_side_up == "BLUE" else opp_picks_list
        red_picks = opp_picks_list if c9_side_up == "BLUE" else c9_picks_list
        blue_bans = all_bans[::2][:5]
        red_bans = all_bans[1::2][:5]
        turn_index = min(len(all_bans) + len(c9_picks_list) + len(opp_picks_list), 20)

    unavailable: Set[str] = (
        fearless_locked
        | set(all_bans)
        | set(c9_picks_list)
        | set(opp_picks_list)
    )

    c9_role_assignment = _assign_picks_to_roles(c9_picks_list, champ_map)
    opp_role_assignment = _assign_picks_to_roles(opp_picks_list, champ_map)
    c9_filled_roles = set(c9_role_assignment.keys())
    opp_filled_roles = set(opp_role_assignment.keys())

    # Current turn metadata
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

    # 1. Pinch Radar & Ban Candidates against Opponent's unfilled roles
    pinch_alerts: List[Dict[str, Any]] = []
    ban_candidates: List[Dict[str, Any]] = []

    for role in ROLES:
        role_info = opp_pools[role]
        player_name = role_info["player"]
        remaining_comfort = [
            p for p in role_info["picks"]
            if p["id"] not in unavailable and p["id"] in champ_map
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
                    "bullet": f"{player_name} ({role}) has 0 S/A picks left ({round(role_info['drop_off_wr']*100)}% off-comfort WR).",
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
                    "bullet": f"Ban {cname} → {player_name} ({role}) drops to 0 S/A comfort picks!",
                }
            )

        for p in remaining_comfort:
            champ = champ_map[p["id"]]
            is_last_pinch = len(s_a_remaining) == 1 and p["tier"] in ("S", "A")
            is_double_pinch = len(s_a_remaining) == 2 and p["tier"] in ("S", "A")
            pinch_bonus = 26.0 if is_last_pinch else (11.0 if is_double_pinch else 0.0)
            score = (p["wr"] * 52.0) + (min(p["games"], 12) * 2.6) + pinch_bonus
            b1 = f"{player_name}: {round(p['wr']*100)}% WR ({p['games']}G)"
            b2 = (
                f"Leaves {player_name} with 0 S/A picks"
                if is_last_pinch
                else (f"Squeezes {role} down to 1 pick" if is_double_pinch else f"Denies {p['tier']}-tier {role} comfort")
            )
            ban_candidates.append(
                {
                    "id": p["id"],
                    "name": champ["name"],
                    "role": role,
                    "icon": champ.get("icon", champ_icon_url(p["id"])),
                    "splash": champ.get("splash", champ_splash_url(p["id"])),
                    "badge": "PINCH BAN" if is_last_pinch else ("POOL SQUEEZE" if is_double_pinch else "HIGH THREAT"),
                    "score": round(score, 1),
                    "bullets": [b1, b2],
                    "bullet": f"Ban {champ['name']} ({role}) — {b1}; {b2}.",
                }
            )

    # Fallback ban candidates if opponent pools are totally exhausted
    if len(ban_candidates) < 3:
        for c in all_champs:
            if c["id"] not in unavailable and not any(b["id"] == c["id"] for b in ban_candidates):
                ban_candidates.append(
                    {
                        "id": c["id"],
                        "name": c["name"],
                        "role": c["roles"][0],
                        "icon": c.get("icon", champ_icon_url(c["id"])),
                        "splash": c.get("splash", champ_splash_url(c["id"])),
                        "badge": "META DENY",
                        "score": 40.0,
                        "bullets": [f"Strong pro {c['roles'][0]} flex", "Blocks late counter-pick"],
                        "bullet": f"Ban {c['name']} ({c['roles'][0]}) — strong meta flex.",
                    }
                )
            if len(ban_candidates) >= 5:
                break

    ban_candidates.sort(key=lambda x: x["score"], reverse=True)

    # 2. Cloud9 Kia Pick Candidates for unfilled C9 roles
    pick_candidates: List[Dict[str, Any]] = []
    c9_has_ap = any("ap" in champ_map[c].get("tags", []) for c in c9_picks_list if c in champ_map)
    c9_has_frontline = any("frontline" in champ_map[c].get("tags", []) for c in c9_picks_list if c in champ_map)

    for role in ROLES:
        if role in c9_filled_roles:
            continue
        c9_role = c9_pools.get(role, {})
        c9_player = c9_role.get("player", f"C9 {role}")
        role_pool = list(c9_role.get("picks", []))
        # Supplement with remaining role champions if a player's recorded pool ran deep in Game 5
        known_ids = {p["id"] for p in role_pool}
        for c in all_champs:
            if role in c["roles"] and c["id"] not in known_ids:
                role_pool.append({"id": c["id"], "games": 2, "wr": 0.52, "tier": "B"})

        for rank_idx, p in enumerate(role_pool[:12]):
            cid = p["id"]
            if cid in unavailable or cid not in champ_map:
                continue
            champ = champ_map[cid]
            score = 56.0 - (rank_idx * 2.8) + (p["wr"] * 28.0) + (min(p["games"], 10) * 1.8)
            b1 = f"{c9_player}: {round(p['wr']*100)}% WR ({p['games']}G)"
            b2 = f"Reliable Cloud9 {role} blind/flex"
            badge = "BEST PICK"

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
            opp_sa_ids = {
                op["id"]
                for op in opp_pools.get(role, {}).get("picks", [])
                if op["tier"] in ("S", "A")
            }

            if ctr_hits:
                score += 14.0
                b2 = f"Counters {ctr_hits[0]}"
                badge = "COUNTER PICK"
            elif cid in opp_sa_ids and role not in opp_filled_roles:
                score += 12.0
                b2 = f"Steals {opp_pools[role]['player']}'s comfort"
                badge = "TAKE & DENY"
            elif syn_hits:
                score += 11.0
                b2 = f"Combos with {syn_hits[0]}"
                badge = "STRONG COMBO"
            elif not c9_has_frontline and "frontline" in champ.get("tags", []) and len(c9_picks_list) >= 2:
                score += 10.0
                b2 = "Adds needed frontline engage"
                badge = "FRONTLINE FIT"
            elif not c9_has_ap and "ap" in champ.get("tags", []) and len(c9_picks_list) >= 2:
                score += 10.0
                b2 = "Balances team magic damage"
                badge = "MAGIC DAMAGE"

            pick_candidates.append(
                {
                    "id": cid,
                    "name": champ["name"],
                    "role": role,
                    "player": c9_player,
                    "icon": champ.get("icon", champ_icon_url(cid)),
                    "splash": champ.get("splash", champ_splash_url(cid)),
                    "badge": badge,
                    "score": round(score, 1),
                    "bullets": [b1, b2],
                    "bullet": f"Pick {champ['name']} for {c9_player} ({role}) — {b1}; {b2}.",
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
    if len(top_picks) < 3:
        for cand in pick_candidates:
            if not any(x["id"] == cand["id"] for x in top_picks):
                top_picks.append(cand)
            if len(top_picks) == 3:
                break

    # 3. Opponent AI Auto-Response Move (realistic GRID-driven ban or pick)
    opponent_ai_move: Optional[Dict[str, Any]] = None
    if not turn_info["complete"] and turn_info["actor"] == "OPPONENT":
        if turn_info["action"] == "BAN":
            # Opponent bans Cloud9 Kia's highest-threat remaining comfort on unfilled C9 roles
            opp_ban_pool: List[Tuple[float, str, str, str]] = []
            for role in ROLES:
                if role in c9_filled_roles:
                    continue
                c9_r = c9_pools.get(role, {})
                c9_p = c9_r.get("player", role)
                for idx, p in enumerate(c9_r.get("picks", [])[:5]):
                    if p["id"] in unavailable or p["id"] not in champ_map:
                        continue
                    sc = (p["wr"] * 50.0) + (min(p["games"], 10) * 2.5) - idx * 2.0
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
            # Opponent picks best comfort champion for one of its unfilled roles
            opp_pick_pool: List[Tuple[float, str, str, str]] = []
            for role in ROLES:
                if role in opp_filled_roles:
                    continue
                r_info = opp_pools[role]
                p_name = r_info["player"]
                rem = [p for p in r_info["picks"] if p["id"] not in unavailable and p["id"] in champ_map]
                sa_rem = [p for p in rem if p["tier"] in ("S", "A")]
                urgency = 14.0 if len(sa_rem) == 1 else 0.0
                for idx, p in enumerate(rem[:6]):
                    sc = (p["wr"] * 48.0) + (min(p["games"], 10) * 2.4) + urgency - idx * 2.5
                    opp_pick_pool.append((sc, p["id"], role, f"{p_name} comfort pick"))
                if not rem:
                    for c in all_champs:
                        if role in c["roles"] and c["id"] not in unavailable:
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

    # 4. Structured 5v5 Player Slots for Left (Blue) & Right (Red) Arena Columns
    c9_slots = []
    opp_slots = []
    for role in ROLES:
        c9_cid = c9_role_assignment.get(role)
        c9_ch = champ_map.get(c9_cid) if c9_cid else None
        c9_slots.append(
            {
                "role": role,
                "player": c9_pools[role]["player"],
                "picked": bool(c9_ch),
                "champ_id": c9_cid,
                "champ_name": c9_ch["name"] if c9_ch else None,
                "icon": c9_ch.get("icon", champ_icon_url(c9_cid)) if c9_ch and c9_cid else None,
                "splash": c9_ch.get("splash", champ_splash_url(c9_cid)) if c9_ch and c9_cid else None,
            }
        )

        opp_cid = opp_role_assignment.get(role)
        opp_ch = champ_map.get(opp_cid) if opp_cid else None
        opp_rem_sa = [
            p for p in opp_pools[role]["picks"]
            if p["tier"] in ("S", "A") and p["id"] not in unavailable and p["id"] in champ_map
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

    # Active AI Coach cards for the top bar (Ban cards on Ban turn, Pick cards on Pick turn)
    active_action = turn_info["action"]
    top_cards = (ban_candidates[:3] if active_action == "BAN" else top_picks[:3])

    # Post-Draft 3-Bullet Summary when all 20 turns finish
    post_summary: List[str] = []
    if turn_info["complete"]:
        pinched_roles = [
            s["player"] for s in opp_slots
            if not any(p["id"] == s["champ_id"] and p["tier"] in ("S", "A") for p in opp_pools[s["role"]]["picks"])
        ]
        if pinched_roles:
            post_summary.append(f"Fearless Edge: Forced {', '.join(pinched_roles[:2])} off S/A comfort picks.")
        else:
            post_summary.append("Balanced Comfort: Both rosters secured primary comfort roles.")
        if c9_has_frontline and c9_has_ap:
            post_summary.append("Clean Teamfight Mix: Cloud9 Kia has reliable frontline engage + mixed AP/AD damage.")
        elif not c9_has_frontline:
            post_summary.append("Skirmish Tempo: Low frontline tankiness — play side lanes and avoid 5v5 chokes.")
        else:
            post_summary.append("Physical Heavy: Snowball early turret plates before opponent stacks armor.")
        post_summary.append(
            f"Next Bo5 Step: Locking this game burns +10 more champions ({len(fearless_locked) + 10} total locked in Game {len(previous_games) + 2})."
        )

    c9_picks_set = set(c9_picks_list)
    opp_picks_set = set(opp_picks_list)
    bans_set = set(all_bans)

    return {
        "data_source": "official_stl_2026_zst" if use_stl else "pro_snapshot_fallback",
        "opponent_name": opp_name,
        "game_number": len(previous_games) + 1,
        "c9_side": c9_side_up,
        "opp_side": opp_side_up,
        "turn": turn_info,
        "opponent_ai_move": opponent_ai_move,
        "top_cards": top_cards,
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
