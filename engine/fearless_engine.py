"""Backend analytics for Bo5 Fearless Draft & Macro Scouting.

Supports BOTH the official 745-series `STL_DATA_DIR` corpus (`stl_loader.py`)
and the built-in offline snapshot (`pro_dataset.py`), while outputting
strictly short, plain-English coach bullet points.
"""

from typing import Any, Dict, List, Optional, Set

from engine.pro_dataset import (
    C9_ROSTER_COMFORT,
    CHAMP_BY_ID,
    CHAMPIONS,
    OPPONENT_PROFILES,
    ROLES,
)
from engine.stl_loader import C9_TEAM_ID, StlGridCorpus


def compute_fearless_locked(previous_games: List[Dict[str, Any]], valid_ids: Optional[Set[str]] = None) -> List[str]:
    """Return sorted unique champion IDs locked out by prior Bo5 games."""
    allowed = valid_ids if valid_ids is not None else set(CHAMP_BY_ID.keys())
    locked: Set[str] = set()
    for g in previous_games:
        for cid in g.get("c9_picks", []):
            if cid in allowed:
                locked.add(cid)
        for cid in g.get("opp_picks", []):
            if cid in allowed:
                locked.add(cid)
    return sorted(locked)


def build_macro_scouting_brief(opponent_id: str, corpus: Optional[StlGridCorpus] = None) -> Dict[str, Any]:
    """Generate 4 concise stage-ready macro scouting bullets for an opponent."""
    if corpus and corpus.available and opponent_id in corpus.teams:
        return corpus.build_live_scouting_brief(opponent_id)

    profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
    m = profile["macro_metrics"]

    grub_pct = round(m["voidgrub_rate_14m"] * 100)
    drake_pct = round(m["first_drake_rate"] * 100)
    roam_pct = round(m["bot_roam_before_8m"] * 100)
    atakhan_pct = round(m["atakhan_contest_rate"] * 100)
    blue_pct = round(m["blue_win_rate"] * 100)
    red_pct = round(m["red_win_rate"] * 100)
    deep_pct = round(m["game4_5_win_rate"] * 100)

    if grub_pct >= 65:
        early_bullet = (
            f"Trades 1st Drake ({drake_pct}%) for Voidgrubs ({grub_pct}%) — "
            f"Support roams top river before 8:00 in {roam_pct}% of games."
        )
        early_action = "Draft winning bot push or trade cross-map for early bot plates + 1st Drake."
    else:
        early_bullet = (
            f"Stacks early Drakes ({drake_pct}%) over Voidgrubs ({grub_pct}%) — "
            f"Jungler paths bot-to-mid in early clears."
        )
        early_action = "Ward bot tri-brush at 2:45 and take free top Voidgrubs on spawn."

    mid_bullet = (
        f"Forces Atakhan river fights ({atakhan_pct}% contest rate) and averages "
        f"+{m['baron_powerplay_gold']}g on Baron power plays."
    )
    side_bullet = f"Blue {blue_pct}% vs Red {red_pct}% • Game 4–5 win rate: {deep_pct}%."

    return {
        "source": "pro_snapshot_fallback",
        "opponent_id": profile["id"],
        "opponent_name": profile["name"],
        "matches_analyzed": profile["matches_analyzed"],
        "telemetry_games": profile["matches_analyzed"],
        "headline_bullets": [
            {"label": "Early Map (0–14m)", "detail": early_bullet},
            {"label": "Coach Counter-Call", "detail": early_action},
            {"label": "Mid-Game Setup (15–25m)", "detail": mid_bullet},
            {"label": "Side & Bo5 Stamina", "detail": side_bullet},
        ],
    }


def analyze_fearless_draft(
    opponent_id: str,
    previous_games: List[Dict[str, Any]],
    current_bans: List[str],
    c9_picks: List[str],
    opp_picks: List[str],
    c9_side: str = "BLUE",
    corpus: Optional[StlGridCorpus] = None,
) -> Dict[str, Any]:
    """Evaluate current Bo5 Fearless state, detect role pinches, and rank next bans/picks."""
    use_stl = bool(corpus and corpus.available and opponent_id in corpus.teams)
    if use_stl and corpus is not None:
        champ_map = corpus.champ_by_slug
        all_champs = corpus.champions
        opp_pools = corpus.get_active_roster_pools(opponent_id)
        c9_pools = corpus.get_active_roster_pools(C9_TEAM_ID)
        opp_telemetry = corpus.compute_team_telemetry(opponent_id)
        need_grubs = opp_telemetry["first_grub_rate"] >= 0.55
    else:
        champ_map = CHAMP_BY_ID
        all_champs = CHAMPIONS
        profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
        opp_pools = profile["player_pools"]
        c9_pools = {
            r: {
                "player": f"C9 {r}",
                "picks": [{"id": cid, "games": 5, "wr": 0.65, "tier": "S"} for cid in C9_ROSTER_COMFORT[r]],
            }
            for r in ROLES
        }
        need_grubs = profile["macro_metrics"]["voidgrub_rate_14m"] >= 0.65

    fearless_locked = set(compute_fearless_locked(previous_games, set(champ_map.keys())))
    unavailable: Set[str] = (
        fearless_locked
        | set(current_bans)
        | set(c9_picks)
        | set(opp_picks)
    )

    opp_filled_roles: Set[str] = set()
    for cid in opp_picks:
        champ = champ_map.get(cid)
        if champ:
            opp_filled_roles.add(champ["roles"][0])

    c9_filled_roles: Set[str] = set()
    for cid in c9_picks:
        champ = champ_map.get(cid)
        if champ:
            c9_filled_roles.add(champ["roles"][0])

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
                    "bullet": (
                        f"{player_name} ({role}) has 0 S/A comfort picks left — "
                        f"off-comfort win rate drops to {round(role_info['drop_off_wr']*100)}%."
                    ),
                }
            )
        elif len(s_a_remaining) <= 2:
            last_pick = s_a_remaining[0]
            cname = champ_map[last_pick["id"]]["name"]
            wr_pct = round(last_pick["wr"] * 100)
            drop_pct = round(role_info["drop_off_wr"] * 100)
            if len(s_a_remaining) == 1:
                pinch_alerts.append(
                    {
                        "severity": "CRITICAL_PINCH",
                        "role": role,
                        "player": player_name,
                        "target_champ": last_pick["id"],
                        "bullet": (
                            f"Ban or take {cname} → {player_name} ({role}) has 0 S/A picks left "
                            f"({wr_pct}% across {last_pick['games']}G → {drop_pct}% off-comfort)."
                        ),
                    }
                )
            else:
                second_name = champ_map[s_a_remaining[1]["id"]]["name"]
                pinch_alerts.append(
                    {
                        "severity": "PINCH_WATCH",
                        "role": role,
                        "player": player_name,
                        "target_champ": last_pick["id"],
                        "bullet": (
                            f"{player_name} ({role}) down to last 2 S/A picks: {cname} & {second_name}."
                        ),
                    }
                )

        for p in remaining_comfort:
            champ = champ_map[p["id"]]
            pinch_bonus = 24.0 if (len(s_a_remaining) == 1 and p["tier"] in ("S", "A")) else (10.0 if len(s_a_remaining) == 2 else 0.0)
            score = (p["wr"] * 52.0) + (min(p["games"], 12) * 2.6) + pinch_bonus
            why_parts = [
                f"{player_name}'s {p['tier']}-tier ({round(p['wr']*100)}% WR over {p['games']} pro games)"
            ]
            if pinch_bonus >= 20:
                why_parts.append(f"wipes out {player_name}'s last S/A pick")
            ban_candidates.append(
                {
                    "id": p["id"],
                    "name": champ["name"],
                    "role": role,
                    "score": round(score, 1),
                    "bullet": f"Ban {champ['name']} ({role}) — " + "; ".join(why_parts) + ".",
                }
            )

    ban_candidates.sort(key=lambda x: x["score"], reverse=True)

    # Next Best Cloud9 Kia Picks from C9's real player pools + comp balance
    pick_candidates: List[Dict[str, Any]] = []
    c9_has_ap = any("ap" in champ_map[c].get("tags", []) for c in c9_picks if c in champ_map)
    c9_has_frontline = any("frontline" in champ_map[c].get("tags", []) for c in c9_picks if c in champ_map)

    for role in ROLES:
        if role in c9_filled_roles:
            continue
        c9_role = c9_pools.get(role, {})
        c9_player = c9_role.get("player", f"C9 {role}")
        for rank_idx, p in enumerate(c9_role.get("picks", [])):
            cid = p["id"]
            if cid in unavailable or cid not in champ_map:
                continue
            champ = champ_map[cid]
            score = 55.0 - (rank_idx * 3.2) + (p["wr"] * 28.0) + (min(p["games"], 10) * 1.8)
            reasons: List[str] = [
                f"{c9_player} comfort ({round(p['wr']*100)}% WR in {p['games']}G)"
            ]

            syn_hits = [
                champ_map[ally]["name"]
                for ally in c9_picks
                if ally in champ.get("synergy", []) and ally in champ_map
            ]
            if syn_hits:
                score += 11.0 * len(syn_hits)
                reasons.append(f"pairs with {', '.join(syn_hits)}")

            ctr_hits = [
                champ_map[enemy]["name"]
                for enemy in opp_picks
                if enemy in champ.get("counters", []) and enemy in champ_map
            ]
            if ctr_hits:
                score += 13.0 * len(ctr_hits)
                reasons.append(f"counters {', '.join(ctr_hits)}")

            opp_sa_ids = {
                op["id"]
                for op in opp_pools.get(role, {}).get("picks", [])
                if op["tier"] in ("S", "A")
            }
            if cid in opp_sa_ids and role not in opp_filled_roles:
                score += 11.0
                reasons.append(f"denies {opp_pools[role]['player']}'s comfort pick")

            if need_grubs and ("grub_prio" in champ.get("tags", []) or role in ("TOP", "JGL")):
                score += 4.0
            if not c9_has_frontline and "frontline" in champ.get("tags", []) and len(c9_picks) >= 2:
                score += 9.0
                reasons.append("adds missing frontline")
            if not c9_has_ap and "ap" in champ.get("tags", []) and len(c9_picks) >= 2:
                score += 9.0
                reasons.append("adds magic damage")

            pick_candidates.append(
                {
                    "id": cid,
                    "name": champ["name"],
                    "role": role,
                    "player": c9_player,
                    "score": round(score, 1),
                    "bullet": f"Pick {champ['name']} for {c9_player} ({role}) — " + "; ".join(reasons[:2]) + ".",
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

    comp_notes: List[str] = []
    if len(c9_picks) == 0:
        if c9_side.upper() == "BLUE":
            comp_notes.append("Blue Side B1: grab contested S-tier flex or deny an active Pinch Alert pick.")
        else:
            comp_notes.append("Red Side R1–R2: pair strong Jungle + Support engage, save R5 counter-pick.")
    else:
        if not c9_has_frontline:
            comp_notes.append("Comp Check: 0 frontline tanks locked — prioritize engage/frontline next.")
        if not c9_has_ap:
            comp_notes.append("Comp Check: heavy physical damage — add magic damage threat.")
        if c9_has_frontline and c9_has_ap:
            comp_notes.append("Comp Check: frontline & magic/physical damage balanced — use last pick for lane counter.")

    return {
        "data_source": "official_stl_2026_zst" if use_stl else "pro_snapshot_fallback",
        "game_number": len(previous_games) + 1,
        "c9_side": c9_side.upper(),
        "fearless_locked_count": len(fearless_locked),
        "fearless_locked": [
            {"id": cid, "name": champ_map[cid]["name"], "roles": champ_map[cid]["roles"]}
            for cid in sorted(fearless_locked)
        ],
        "unavailable_ids": sorted(unavailable),
        "pinch_alerts": pinch_alerts,
        "recommended_bans": ban_candidates[:3],
        "recommended_picks": top_picks,
        "comp_notes": comp_notes,
        "roster_pools": {
            r: {
                "opp_player": opp_pools[r]["player"],
                "opp_remaining_sa": sum(
                    1 for p in opp_pools[r]["picks"] if p["tier"] in ("S", "A") and p["id"] not in unavailable
                ),
                "c9_player": c9_pools[r]["player"],
            }
            for r in ROLES
        },
        "available_champions": [
            {
                "id": c["id"],
                "name": c["name"],
                "roles": c["roles"],
                "locked_fearless": c["id"] in fearless_locked,
                "unavailable": c["id"] in unavailable,
            }
            for c in all_champs
        ],
    }
