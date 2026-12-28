"""Backend analytics for Bo5 Fearless Draft & Macro Scouting.

All statistical scoring stays inside this module; output returned to the UI
and API consists strictly of concise, plain-English coach bullet points.
"""

from typing import Any, Dict, List, Set

from engine.pro_dataset import (
    C9_ROSTER_COMFORT,
    CHAMP_BY_ID,
    CHAMPIONS,
    OPPONENT_PROFILES,
    ROLES,
)


def compute_fearless_locked(previous_games: List[Dict[str, Any]]) -> List[str]:
    """Return sorted unique champion IDs locked out by prior Bo5 games."""
    locked: Set[str] = set()
    for g in previous_games:
        for cid in g.get("c9_picks", []):
            if cid in CHAMP_BY_ID:
                locked.add(cid)
        for cid in g.get("opp_picks", []):
            if cid in CHAMP_BY_ID:
                locked.add(cid)
    return sorted(locked)


def build_macro_scouting_brief(opponent_id: str) -> Dict[str, Any]:
    """Generate 4 concise stage-ready macro scouting bullets for an opponent."""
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

    if blue_pct - red_pct >= 15:
        side_bullet = (
            f"Heavy Blue-side reliance ({blue_pct}% Blue win rate vs {red_pct}% Red) — "
            f"struggles when forced to blind-pick Top/Mid on Red."
        )
    else:
        side_bullet = (
            f"Balanced side rates ({blue_pct}% Blue / {red_pct}% Red) — "
            f"saves Red R5 counter-pick for Mid or Support."
        )

    if deep_pct <= 40:
        bo5_bullet = (
            f"Sharp Game 4–5 drop-off ({deep_pct}% win rate) once top 2 comfort picks per role are Fearless-locked."
        )
    else:
        bo5_bullet = (
            f"Resilient in Games 4–5 ({deep_pct}% win rate) — target single-role pinch bans instead of spreading bans."
        )

    return {
        "opponent_id": profile["id"],
        "opponent_name": profile["name"],
        "matches_analyzed": profile["matches_analyzed"],
        "headline_bullets": [
            {"label": "Early Map (0–14m)", "detail": early_bullet},
            {"label": "Coach Counter-Call", "detail": early_action},
            {"label": "Mid-Game Setup (15–25m)", "detail": mid_bullet},
            {"label": "Side & Bo5 Stamina", "detail": f"{side_bullet} {bo5_bullet}"},
        ],
    }


def analyze_fearless_draft(
    opponent_id: str,
    previous_games: List[Dict[str, Any]],
    current_bans: List[str],
    c9_picks: List[str],
    opp_picks: List[str],
    c9_side: str = "BLUE",
) -> Dict[str, Any]:
    """Evaluate current Bo5 Fearless state, detect role pinches, and rank next bans/picks."""
    profile = OPPONENT_PROFILES.get(opponent_id) or OPPONENT_PROFILES["tl_lta"]
    fearless_locked = set(compute_fearless_locked(previous_games))
    unavailable: Set[str] = (
        fearless_locked
        | set(current_bans)
        | set(c9_picks)
        | set(opp_picks)
    )

    # Identify which roles are already drafted in the current game
    opp_filled_roles: Set[str] = set()
    for cid in opp_picks:
        champ = CHAMP_BY_ID.get(cid)
        if champ:
            opp_filled_roles.add(champ["roles"][0])

    c9_filled_roles: Set[str] = set()
    for cid in c9_picks:
        champ = CHAMP_BY_ID.get(cid)
        if champ:
            c9_filled_roles.add(champ["roles"][0])

    # 1. Role Pinch Radar: find opponent roles with only 1–2 comfort picks remaining
    pinch_alerts: List[Dict[str, Any]] = []
    ban_candidates: List[Dict[str, Any]] = []

    for role in ROLES:
        role_info = profile["player_pools"][role]
        player_name = role_info["player"]
        remaining_comfort = [
            p for p in role_info["picks"] if p["id"] not in unavailable
        ]
        s_a_remaining = [
            p for p in remaining_comfort if p["tier"] in ("S", "A")
        ]

        if role in opp_filled_roles:
            continue

        if len(s_a_remaining) == 0:
            pinch_alerts.append(
                {
                    "severity": "LOCKED_OUT",
                    "role": role,
                    "player": player_name,
                    "bullet": (
                        f"{player_name} ({role}) is out of S/A comfort picks — "
                        f"expected win rate drops to {round(role_info['drop_off_wr']*100)}%."
                    ),
                }
            )
        elif len(s_a_remaining) == 1:
            last_pick = s_a_remaining[0]
            cname = CHAMP_BY_ID[last_pick["id"]]["name"]
            wr_pct = round(last_pick["wr"] * 100)
            drop_pct = round(role_info["drop_off_wr"] * 100)
            pinch_alerts.append(
                {
                    "severity": "CRITICAL_PINCH",
                    "role": role,
                    "player": player_name,
                    "target_champ": last_pick["id"],
                    "bullet": (
                        f"Ban or take {cname} → {player_name} ({role}) has 0 S/A picks left "
                        f"(drops from {wr_pct}% to {drop_pct}% win rate)."
                    ),
                }
            )

        for p in remaining_comfort:
            champ = CHAMP_BY_ID[p["id"]]
            pinch_bonus = 22.0 if (len(s_a_remaining) == 1 and p["tier"] in ("S", "A")) else (10.0 if len(s_a_remaining) == 2 else 0.0)
            score = (p["wr"] * 55.0) + (p["games"] * 2.5) + pinch_bonus
            why_parts = [
                f"{player_name}'s {p['tier']}-tier comfort ({round(p['wr']*100)}% win rate across {p['games']} games)"
            ]
            if pinch_bonus >= 20:
                why_parts.append(f"exhausts {player_name}'s remaining S/A pool")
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

    # 2. Next Best Cloud9 Picks for unfilled roles
    pick_candidates: List[Dict[str, Any]] = []
    c9_has_ap = any("ap" in CHAMP_BY_ID[c]["tags"] for c in c9_picks if c in CHAMP_BY_ID)
    c9_has_frontline = any("frontline" in CHAMP_BY_ID[c]["tags"] for c in c9_picks if c in CHAMP_BY_ID)
    need_grubs = profile["macro_metrics"]["voidgrub_rate_14m"] >= 0.65

    for role in ROLES:
        if role in c9_filled_roles:
            continue
        comfort_list = C9_ROSTER_COMFORT.get(role, [])
        for rank_idx, cid in enumerate(comfort_list):
            if cid in unavailable:
                continue
            champ = CHAMP_BY_ID[cid]
            score = 60.0 - (rank_idx * 4.5) + (champ["teamfight"] * 2.2) + (champ["early"] * 1.4)
            reasons: List[str] = []

            # Synergy with already locked C9 champions
            syn_hits = [
                CHAMP_BY_ID[ally]["name"]
                for ally in c9_picks
                if ally in champ.get("synergy", []) and ally in CHAMP_BY_ID
            ]
            if syn_hits:
                score += 11.0 * len(syn_hits)
                reasons.append(f"pairs cleanly with {', '.join(syn_hits)}")

            # Direct counter against already revealed opponent champions
            ctr_hits = [
                CHAMP_BY_ID[enemy]["name"]
                for enemy in opp_picks
                if enemy in champ.get("counters", []) and enemy in CHAMP_BY_ID
            ]
            if ctr_hits:
                score += 13.0 * len(ctr_hits)
                reasons.append(f"counters {', '.join(ctr_hits)}")

            # Deny opponent's last pinch pick
            opp_pool_ids = {
                p["id"]
                for p in profile["player_pools"].get(role, {}).get("picks", [])
                if p["tier"] == "S"
            }
            if cid in opp_pool_ids and role not in opp_filled_roles:
                score += 9.5
                reasons.append(f"denies {profile['player_pools'][role]['player']}'s S-tier pick")

            # Comp balance & macro objective fit
            if need_grubs and "grub_prio" in champ["tags"]:
                score += 7.0
                reasons.append("contests early Voidgrubs")
            if not c9_has_frontline and "frontline" in champ["tags"] and len(c9_picks) >= 2:
                score += 8.0
                reasons.append("adds needed frontline")
            if not c9_has_ap and "ap" in champ["tags"] and len(c9_picks) >= 2:
                score += 8.0
                reasons.append("balances magic damage")

            if not reasons:
                reasons.append(f"top Cloud9 {role} comfort with strong 5v5 scaling")

            pick_candidates.append(
                {
                    "id": cid,
                    "name": champ["name"],
                    "role": role,
                    "score": round(score, 1),
                    "bullet": f"Pick {champ['name']} ({role}) — " + "; ".join(reasons[:2]) + ".",
                }
            )

    pick_candidates.sort(key=lambda x: x["score"], reverse=True)

    # Deduplicate top picks across roles so coach gets varied actionable choices
    top_picks: List[Dict[str, Any]] = []
    seen_pick_ids: Set[str] = set()
    for cand in pick_candidates:
        if cand["id"] not in seen_pick_ids:
            top_picks.append(cand)
            seen_pick_ids.add(cand["id"])
        if len(top_picks) == 4:
            break

    # Comp readiness check bullets
    comp_notes: List[str] = []
    if len(c9_picks) == 0:
        if c9_side.upper() == "BLUE":
            comp_notes.append("Blue Side B1 Priority: secure contested S-tier flex or deny opponent's last pinch pick.")
        else:
            comp_notes.append("Red Side R1–R2 Priority: trade strong bot duo + jungle skirmisher, save R5 counter-pick.")
    else:
        if not c9_has_frontline:
            comp_notes.append("Comp Check: no frontline locked yet — prioritize tank/engage in remaining slots.")
        if not c9_has_ap:
            comp_notes.append("Comp Check: full physical damage so far — add AP threat in Mid/Top/Jungle.")
        if c9_has_frontline and c9_has_ap:
            comp_notes.append("Comp Check: damage mix and frontline balanced — focus final pick on lane counter.")

    return {
        "game_number": len(previous_games) + 1,
        "c9_side": c9_side.upper(),
        "fearless_locked_count": len(fearless_locked),
        "fearless_locked": [
            {"id": cid, "name": CHAMP_BY_ID[cid]["name"], "roles": CHAMP_BY_ID[cid]["roles"]}
            for cid in sorted(fearless_locked)
        ],
        "unavailable_ids": sorted(unavailable),
        "pinch_alerts": pinch_alerts,
        "recommended_bans": ban_candidates[:3],
        "recommended_picks": top_picks,
        "comp_notes": comp_notes,
        "available_champions": [
            {
                "id": c["id"],
                "name": c["name"],
                "roles": c["roles"],
                "locked_fearless": c["id"] in fearless_locked,
                "unavailable": c["id"] in unavailable,
            }
            for c in CHAMPIONS
        ],
    }
