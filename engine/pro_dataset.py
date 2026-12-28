"""Normalized League of Legends pro dataset & champion metadata.

Matches the normalized shape produced by `grid_client.py` so coaches and judges
can test Bo5 Fearless Drafts immediately even before setting `GRID_API_KEY`.
"""

ROLES = ["TOP", "JGL", "MID", "BOT", "SUP"]

CHAMPIONS = [
    # TOP
    {"id": "ksante", "name": "K'Sante", "roles": ["TOP"], "tags": ["frontline", "peel"], "early": 6, "teamfight": 9, "counters": ["jax", "gnar"], "synergy": ["vi", "ori", "jinx"]},
    {"id": "rumble", "name": "Rumble", "roles": ["TOP"], "tags": ["ap", "grub_prio", "teamfight"], "early": 9, "teamfight": 9, "counters": ["ksante", "renekton"], "synergy": ["jarvan", "vi", "missfortune"]},
    {"id": "jax", "name": "Jax", "roles": ["TOP"], "tags": ["sidelane", "skirmish"], "early": 6, "teamfight": 7, "counters": ["renekton", "camille"], "synergy": ["sejuani", "ahri"]},
    {"id": "renekton", "name": "Renekton", "roles": ["TOP"], "tags": ["grub_prio", "dive"], "early": 9, "teamfight": 6, "counters": ["ambessa", "yasuo"], "synergy": ["nidalee", "sejuani", "taliyah"]},
    {"id": "gnar", "name": "Gnar", "roles": ["TOP"], "tags": ["sidelane", "teamfight"], "early": 7, "teamfight": 8, "counters": ["ornn", "sion"], "synergy": ["jarvan", "ori"]},
    {"id": "ambessa", "name": "Ambessa", "roles": ["TOP"], "tags": ["dive", "skirmish"], "early": 7, "teamfight": 8, "counters": ["gnar", "aurora"], "synergy": ["sejuani", "yone"]},
    {"id": "ornn", "name": "Ornn", "roles": ["TOP"], "tags": ["frontline", "scaling", "teamfight"], "early": 5, "teamfight": 10, "counters": ["renekton"], "synergy": ["jinx", "azir", "viktor"]},

    # JGL
    {"id": "vi", "name": "Vi", "roles": ["JGL"], "tags": ["dive", "lockdown"], "early": 7, "teamfight": 8, "counters": ["ahri", "zeri"], "synergy": ["ahri", "ori", "ambessa"]},
    {"id": "sejuani", "name": "Sejuani", "roles": ["JGL"], "tags": ["frontline", "melee_enable"], "early": 6, "teamfight": 9, "counters": ["wukong"], "synergy": ["jax", "yone", "renekton"]},
    {"id": "skarn", "name": "Skarner", "roles": ["JGL"], "tags": ["frontline", "grub_prio", "pick"], "early": 8, "teamfight": 9, "counters": ["vi", "xin"], "synergy": ["ori", "kalista"]},
    {"id": "wukong", "name": "Wukong", "roles": ["JGL"], "tags": ["dive", "teamfight"], "early": 7, "teamfight": 9, "counters": ["maokai"], "synergy": ["yasuo", "ori", "rumble"]},
    {"id": "xin", "name": "Xin Zhao", "roles": ["JGL"], "tags": ["grub_prio", "skirmish"], "early": 9, "teamfight": 7, "counters": ["sejuani", "zyra"], "synergy": ["ori", "taliyah"]},
    {"id": "maokai", "name": "Maokai", "roles": ["JGL", "SUP"], "tags": ["frontline", "objective_zone"], "early": 5, "teamfight": 9, "counters": ["vi"], "synergy": ["jayce", "ezreal", "varus"]},
    {"id": "nidalee", "name": "Nidalee", "roles": ["JGL"], "tags": ["ap", "grub_prio", "poke"], "early": 9, "teamfight": 5, "counters": ["maokai"], "synergy": ["renekton", "jayce"]},

    # MID
    {"id": "azir", "name": "Azir", "roles": ["MID"], "tags": ["ap", "scaling", "teamfight"], "early": 6, "teamfight": 10, "counters": ["ori", "viktor"], "synergy": ["ornn", "sejuani", "xayah"]},
    {"id": "ahri", "name": "Ahri", "roles": ["MID"], "tags": ["ap", "pick", "skirmish"], "early": 7, "teamfight": 8, "counters": ["taliyah", "yone"], "synergy": ["vi", "wukong"]},
    {"id": "ori", "name": "Orianna", "roles": ["MID"], "tags": ["ap", "teamfight", "ball_delivery"], "early": 7, "teamfight": 10, "counters": ["syndra"], "synergy": ["vi", "wukong", "skarn", "gnar"]},
    {"id": "taliyah", "name": "Taliyah", "roles": ["MID"], "tags": ["ap", "roam", "anti_dash"], "early": 8, "teamfight": 8, "counters": ["ambessa", "kalista", "vi"], "synergy": ["renekton", "xin", "nautilus"]},
    {"id": "yone", "name": "Yone", "roles": ["MID", "TOP"], "tags": ["ad", "dive", "scaling"], "early": 6, "teamfight": 9, "counters": ["ori"], "synergy": ["sejuani", "rell", "maokai"]},
    {"id": "aurora", "name": "Aurora", "roles": ["MID", "TOP"], "tags": ["ap", "dive", "teamfight"], "early": 8, "teamfight": 9, "counters": ["azir"], "synergy": ["wukong", "vi", "rell"]},
    {"id": "viktor", "name": "Viktor", "roles": ["MID"], "tags": ["ap", "scaling", "zone"], "early": 6, "teamfight": 9, "counters": ["ahri"], "synergy": ["ornn", "maokai"]},

    # BOT
    {"id": "kalista", "name": "Kalista", "roles": ["BOT"], "tags": ["grub_prio", "drake_secure"], "early": 10, "teamfight": 6, "counters": ["ezreal", "xayah"], "synergy": ["renata", "rell", "nautilus"]},
    {"id": "varus", "name": "Varus", "roles": ["BOT"], "tags": ["poke", "pick", "lane_prio"], "early": 8, "teamfight": 7, "counters": ["kalista", "kaisa"], "synergy": ["maokai", "braum", "rell"]},
    {"id": "xayah", "name": "Xayah", "roles": ["BOT"], "tags": ["anti_dive", "scaling"], "early": 6, "teamfight": 9, "counters": ["vi", "wukong", "kaisa"], "synergy": ["rakan", "ornn"]},
    {"id": "kaisa", "name": "Kai'Sa", "roles": ["BOT"], "tags": ["dive", "scaling"], "early": 5, "teamfight": 9, "counters": ["ezreal"], "synergy": ["nautilus", "rell", "vi"]},
    {"id": "jinx", "name": "Jinx", "roles": ["BOT"], "tags": ["scaling", "teamfight"], "early": 5, "teamfight": 10, "counters": ["varus"], "synergy": ["braum", "lulu", "ornn", "ksante"]},
    {"id": "ezreal", "name": "Ezreal", "roles": ["BOT"], "tags": ["poke", "safe_weakside"], "early": 7, "teamfight": 7, "counters": ["jinx"], "synergy": ["leona", "karma", "maokai"]},
    {"id": "missfortune", "name": "Miss Fortune", "roles": ["BOT"], "tags": ["lane_prio", "wombo"], "early": 8, "teamfight": 8, "counters": ["xayah"], "synergy": ["rell", "leona", "rumble"]},

    # SUP
    {"id": "rell", "name": "Rell", "roles": ["SUP"], "tags": ["engage", "wombo", "frontline"], "early": 7, "teamfight": 10, "counters": ["nautilus"], "synergy": ["missfortune", "kaisa", "ori", "aurora"]},
    {"id": "rakan", "name": "Rakan", "roles": ["SUP"], "tags": ["engage", "mobility"], "early": 7, "teamfight": 9, "counters": ["leona"], "synergy": ["xayah", "ori", "yone"]},
    {"id": "nautilus", "name": "Nautilus", "roles": ["SUP"], "tags": ["engage", "lockdown"], "early": 8, "teamfight": 8, "counters": ["rakan"], "synergy": ["kaisa", "kalista", "taliyah"]},
    {"id": "braum", "name": "Braum", "roles": ["SUP"], "tags": ["anti_dive", "peel"], "early": 6, "teamfight": 9, "counters": ["rell", "leona", "missfortune"], "synergy": ["jinx", "varus", "lucian"]},
    {"id": "renata", "name": "Renata Glasc", "roles": ["SUP"], "tags": ["anti_dive", "lane_prio"], "early": 8, "teamfight": 9, "counters": ["wukong", "vi", "rell"], "synergy": ["kalista", "varus"]},
    {"id": "leona", "name": "Leona", "roles": ["SUP"], "tags": ["engage", "lockdown"], "early": 8, "teamfight": 8, "counters": ["renata"], "synergy": ["missfortune", "ezreal", "kaisa"]},
    {"id": "poppy", "name": "Poppy", "roles": ["SUP", "TOP", "JGL"], "tags": ["anti_dash", "peel"], "early": 8, "teamfight": 8, "counters": ["rakan", "ambessa", "kalista", "wukong"], "synergy": ["varus", "jinx"]},
]

CHAMP_BY_ID = {c["id"]: c for c in CHAMPIONS}

OPPONENT_PROFILES = {
    "tl_lta": {
        "id": "tl_lta",
        "name": "Team Liquid (LTA Split Playoffs)",
        "grid_team_id": "grid:team:lol:tl-2026",
        "matches_analyzed": 18,
        "macro_metrics": {
            "blue_win_rate": 0.67,
            "red_win_rate": 0.44,
            "voidgrub_rate_14m": 0.78,
            "first_drake_rate": 0.36,
            "atakhan_contest_rate": 0.82,
            "baron_powerplay_gold": 2840,
            "bot_roam_before_8m": 0.74,
            "game4_5_win_rate": 0.33,
        },
        "player_pools": {
            "TOP": {
                "player": "Impact",
                "picks": [
                    {"id": "rumble", "games": 7, "wr": 0.71, "tier": "S"},
                    {"id": "ksante", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "renekton", "games": 3, "wr": 0.66, "tier": "A"},
                    {"id": "ornn", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.38,
            },
            "JGL": {
                "player": "UmTi",
                "picks": [
                    {"id": "skarn", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "sejuani", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "maokai", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "xin", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.35,
            },
            "MID": {
                "player": "APA",
                "picks": [
                    {"id": "taliyah", "games": 7, "wr": 0.71, "tier": "S"},
                    {"id": "azir", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "ori", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "yone", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.36,
            },
            "BOT": {
                "player": "Yeon",
                "picks": [
                    {"id": "kalista", "games": 6, "wr": 0.83, "tier": "S"},
                    {"id": "varus", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "kaisa", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "ezreal", "games": 3, "wr": 0.67, "tier": "A"},
                ],
                "drop_off_wr": 0.48,
            },
            "SUP": {
                "player": "CoreJJ",
                "picks": [
                    {"id": "rell", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "renata", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "rakan", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "nautilus", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.40,
            },
        },
        "sample_bo5_history": [
            {"game": 1, "winner": "Cloud9", "c9_picks": ["gnar", "vi", "ahri", "xayah", "rakan"], "opp_picks": ["ksante", "skarn", "ori", "varus", "rell"]},
            {"game": 2, "winner": "Team Liquid", "c9_picks": ["jax", "wukong", "viktor", "jinx", "braum"], "opp_picks": ["rumble", "maokai", "taliyah", "kalista", "renata"]},
            {"game": 3, "winner": "Cloud9", "c9_picks": ["ambessa", "xin", "aurora", "missfortune", "leona"], "opp_picks": ["ornn", "sejuani", "azir", "ezreal", "nautilus"]},
        ],
    },
    "fly_lta": {
        "id": "fly_lta",
        "name": "FlyQuest (LTA Upper Bracket Finals)",
        "grid_team_id": "grid:team:lol:fly-2026",
        "matches_analyzed": 16,
        "macro_metrics": {
            "blue_win_rate": 0.60,
            "red_win_rate": 0.63,
            "voidgrub_rate_14m": 0.48,
            "first_drake_rate": 0.72,
            "atakhan_contest_rate": 0.69,
            "baron_powerplay_gold": 3210,
            "bot_roam_before_8m": 0.39,
            "game4_5_win_rate": 0.67,
        },
        "player_pools": {
            "TOP": {
                "player": "Bwipo",
                "picks": [
                    {"id": "renekton", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "ambessa", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "ornn", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "rumble", "games": 3, "wr": 0.67, "tier": "A"},
                ],
                "drop_off_wr": 0.45,
            },
            "JGL": {
                "player": "Inspired",
                "picks": [
                    {"id": "wukong", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "vi", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "nidalee", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "sejuani", "games": 3, "wr": 0.67, "tier": "A"},
                ],
                "drop_off_wr": 0.44,
            },
            "MID": {
                "player": "Quad",
                "picks": [
                    {"id": "ori", "games": 6, "wr": 0.83, "tier": "S"},
                    {"id": "viktor", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "azir", "games": 3, "wr": 0.67, "tier": "A"},
                    {"id": "ahri", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.39,
            },
            "BOT": {
                "player": "Massu",
                "picks": [
                    {"id": "jinx", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "xayah", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "kaisa", "games": 3, "wr": 0.67, "tier": "A"},
                    {"id": "varus", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.42,
            },
            "SUP": {
                "player": "Busio",
                "picks": [
                    {"id": "braum", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "rakan", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "poppy", "games": 3, "wr": 0.67, "tier": "A"},
                    {"id": "rell", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.41,
            },
        },
        "sample_bo5_history": [
            {"game": 1, "winner": "FlyQuest", "c9_picks": ["ksante", "xin", "ahri", "kalista", "renata"], "opp_picks": ["renekton", "wukong", "ori", "jinx", "braum"]},
            {"game": 2, "winner": "Cloud9", "c9_picks": ["rumble", "vi", "taliyah", "varus", "rell"], "opp_picks": ["ornn", "sejuani", "viktor", "xayah", "rakan"]},
        ],
    },
}

C9_ROSTER_COMFORT = {
    "TOP": ["gnar", "rumble", "jax", "ksante", "ambessa", "renekton", "ornn"],
    "JGL": ["vi", "wukong", "skarn", "xin", "sejuani", "maokai", "nidalee"],
    "MID": ["ahri", "aurora", "ori", "yone", "taliyah", "azir", "viktor"],
    "BOT": ["kaisa", "kalista", "xayah", "missfortune", "jinx", "varus", "ezreal"],
    "SUP": ["rell", "rakan", "nautilus", "poppy", "braum", "leona", "renata"],
}
