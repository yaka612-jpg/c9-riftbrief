"""Normalized League of Legends pro dataset & champion metadata (fallback snapshot)."""

from engine.ddragon_map import SLUG_TO_DDRAGON_ID, champ_icon_url, champ_splash_url

ROLES = ["TOP", "JGL", "MID", "BOT", "SUP"]

_EXTRA_ROLE_DEFAULTS = {
    "aatrox": ["TOP"], "akali": ["MID", "TOP"], "alistar": ["SUP"], "amumu": ["JGL", "SUP"],
    "anivia": ["MID"], "annie": ["MID"], "aphelios": ["BOT"], "ashe": ["BOT", "SUP"],
    "aurelionsol": ["MID"], "bard": ["SUP"], "blitzcrank": ["SUP"], "brand": ["SUP", "JGL"],
    "caitlyn": ["BOT"], "camille": ["TOP"], "cassiopeia": ["MID"], "chogath": ["TOP", "MID"],
    "corki": ["MID", "BOT"], "darius": ["TOP"], "diana": ["JGL", "MID"], "drmundo": ["TOP", "JGL"],
    "draven": ["BOT"], "ekko": ["JGL", "MID"], "elise": ["JGL"], "fiddlesticks": ["JGL"],
    "fiora": ["TOP"], "galio": ["MID", "SUP"], "gangplank": ["TOP"], "garen": ["TOP"],
    "gragas": ["TOP", "JGL"], "gwen": ["TOP"], "hecarim": ["JGL"], "hwei": ["MID", "BOT"],
    "irelia": ["TOP", "MID"], "ivern": ["JGL"], "janna": ["SUP"], "jarvaniv": ["JGL"],
    "jayce": ["TOP", "MID"], "jhin": ["BOT"], "karma": ["SUP", "MID"], "karthus": ["JGL"],
    "kassadin": ["MID"], "kennen": ["TOP"], "khazix": ["JGL"], "kindred": ["JGL"],
    "kled": ["TOP"], "kogmaw": ["BOT"], "leblanc": ["MID"], "leesin": ["JGL"],
    "lillia": ["JGL"], "lissandra": ["MID"], "locke": ["JGL", "MID"], "lucian": ["BOT"],
    "lulu": ["SUP"], "lux": ["SUP", "MID"], "malphite": ["TOP"], "malzahar": ["MID"],
    "mel": ["MID", "SUP"], "milio": ["SUP"], "mordekaiser": ["TOP"], "morgana": ["SUP"],
    "naafiri": ["JGL", "MID"], "nami": ["SUP"], "nasus": ["TOP"], "neeko": ["SUP", "MID"],
    "nilah": ["BOT"], "nocturne": ["JGL"], "olaf": ["TOP", "JGL"], "pantheon": ["JGL", "SUP"],
    "pyke": ["SUP"], "qiyana": ["JGL", "MID"], "quinn": ["TOP"], "rammus": ["JGL"],
    "reksai": ["JGL"], "riven": ["TOP"], "ryze": ["MID"], "senna": ["BOT", "SUP"],
    "seraphine": ["SUP", "BOT"], "sett": ["TOP", "SUP"], "shen": ["TOP", "SUP"], "shyvana": ["JGL"],
    "singed": ["TOP"], "sion": ["TOP"], "sivir": ["BOT"], "smolder": ["BOT", "MID"],
    "sona": ["SUP"], "soraka": ["SUP"], "swain": ["SUP", "MID"], "sylas": ["MID"],
    "syndra": ["MID"], "tahmkench": ["SUP", "TOP"], "talon": ["MID", "JGL"], "taric": ["SUP"],
    "thresh": ["SUP"], "tristana": ["MID", "BOT"], "trundle": ["JGL", "TOP"], "tryndamere": ["TOP"],
    "twistedfate": ["MID"], "twitch": ["BOT"], "udyr": ["JGL", "TOP"], "urgot": ["TOP"],
    "vayne": ["BOT", "TOP"], "veigar": ["MID"], "vex": ["MID"], "viego": ["JGL"],
    "vladimir": ["TOP", "MID"], "volibear": ["TOP", "JGL"], "warwick": ["JGL", "TOP"],
    "xerath": ["MID", "SUP"], "yasuo": ["MID", "TOP"], "yorick": ["TOP"], "yunara": ["BOT"],
    "yuumi": ["SUP"], "zaahen": ["TOP", "JGL"], "zac": ["JGL", "TOP"], "zed": ["MID", "JGL"],
    "zeri": ["BOT"], "ziggs": ["BOT", "MID"], "zilean": ["SUP", "MID"], "zoe": ["MID"],
    "zyra": ["JGL", "SUP"],
}

_RAW_CHAMPIONS = [
    # TOP
    {"id": "ksante", "name": "K'Sante", "roles": ["TOP"], "tags": ["frontline", "peel"], "counters": ["jax", "gnar"], "synergy": ["vi", "orianna", "jinx"]},
    {"id": "rumble", "name": "Rumble", "roles": ["TOP"], "tags": ["ap", "grub_prio", "teamfight"], "counters": ["ksante", "renekton"], "synergy": ["vi", "missfortune"]},
    {"id": "jax", "name": "Jax", "roles": ["TOP"], "tags": ["sidelane", "skirmish"], "counters": ["renekton"], "synergy": ["sejuani", "ahri"]},
    {"id": "renekton", "name": "Renekton", "roles": ["TOP"], "tags": ["frontline", "grub_prio", "dive"], "counters": ["ambessa"], "synergy": ["nidalee", "sejuani", "taliyah"]},
    {"id": "gnar", "name": "Gnar", "roles": ["TOP"], "tags": ["frontline", "sidelane", "teamfight"], "counters": ["ornn"], "synergy": ["vi", "orianna"]},
    {"id": "ambessa", "name": "Ambessa", "roles": ["TOP"], "tags": ["dive", "skirmish"], "counters": ["gnar", "aurora"], "synergy": ["sejuani", "yone"]},
    {"id": "ornn", "name": "Ornn", "roles": ["TOP"], "tags": ["frontline", "scaling", "teamfight"], "counters": ["renekton"], "synergy": ["jinx", "azir", "viktor"]},

    # JGL
    {"id": "vi", "name": "Vi", "roles": ["JGL"], "tags": ["dive", "lockdown"], "counters": ["ahri"], "synergy": ["ahri", "orianna", "ambessa"]},
    {"id": "sejuani", "name": "Sejuani", "roles": ["JGL"], "tags": ["frontline", "melee_enable"], "counters": ["wukong"], "synergy": ["jax", "yone", "renekton"]},
    {"id": "skarner", "name": "Skarner", "roles": ["JGL"], "tags": ["frontline", "grub_prio", "pick"], "counters": ["vi", "xinzhao"], "synergy": ["orianna", "kalista"]},
    {"id": "wukong", "name": "Wukong", "roles": ["JGL"], "tags": ["frontline", "dive", "teamfight"], "counters": ["maokai"], "synergy": ["orianna", "rumble"]},
    {"id": "xinzhao", "name": "Xin Zhao", "roles": ["JGL"], "tags": ["frontline", "grub_prio", "skirmish"], "counters": ["sejuani"], "synergy": ["orianna", "taliyah"]},
    {"id": "maokai", "name": "Maokai", "roles": ["JGL", "SUP"], "tags": ["ap", "frontline", "objective_zone"], "counters": ["vi"], "synergy": ["ezreal", "varus"]},
    {"id": "nidalee", "name": "Nidalee", "roles": ["JGL"], "tags": ["ap", "grub_prio", "poke"], "counters": ["maokai"], "synergy": ["renekton"]},

    # MID
    {"id": "azir", "name": "Azir", "roles": ["MID"], "tags": ["ap", "scaling", "teamfight"], "counters": ["orianna", "viktor"], "synergy": ["ornn", "sejuani", "xayah"]},
    {"id": "ahri", "name": "Ahri", "roles": ["MID"], "tags": ["ap", "pick", "skirmish"], "counters": ["taliyah", "yone"], "synergy": ["vi", "wukong"]},
    {"id": "orianna", "name": "Orianna", "roles": ["MID"], "tags": ["ap", "teamfight"], "counters": ["viktor"], "synergy": ["vi", "wukong", "skarner", "gnar"]},
    {"id": "taliyah", "name": "Taliyah", "roles": ["MID"], "tags": ["ap", "roam", "anti_dash"], "counters": ["ambessa", "kalista", "vi"], "synergy": ["renekton", "xinzhao", "nautilus"]},
    {"id": "yone", "name": "Yone", "roles": ["MID", "TOP"], "tags": ["ad", "dive", "scaling"], "counters": ["orianna"], "synergy": ["sejuani", "rell", "maokai"]},
    {"id": "aurora", "name": "Aurora", "roles": ["MID", "TOP"], "tags": ["ap", "dive", "teamfight"], "counters": ["azir"], "synergy": ["wukong", "vi", "rell"]},
    {"id": "viktor", "name": "Viktor", "roles": ["MID"], "tags": ["ap", "scaling", "zone"], "counters": ["ahri"], "synergy": ["ornn", "maokai"]},

    # BOT
    {"id": "kalista", "name": "Kalista", "roles": ["BOT"], "tags": ["grub_prio", "drake_secure"], "counters": ["ezreal", "xayah"], "synergy": ["renataglasc", "rell", "nautilus"]},
    {"id": "varus", "name": "Varus", "roles": ["BOT"], "tags": ["poke", "pick", "lane_prio"], "counters": ["kalista", "kaisa"], "synergy": ["maokai", "braum", "rell"]},
    {"id": "xayah", "name": "Xayah", "roles": ["BOT"], "tags": ["anti_dive", "scaling"], "counters": ["vi", "wukong", "kaisa"], "synergy": ["rakan", "ornn"]},
    {"id": "kaisa", "name": "Kai'Sa", "roles": ["BOT"], "tags": ["dive", "scaling"], "counters": ["ezreal"], "synergy": ["nautilus", "rell", "vi"]},
    {"id": "jinx", "name": "Jinx", "roles": ["BOT"], "tags": ["scaling", "teamfight"], "counters": ["varus"], "synergy": ["braum", "ornn", "ksante"]},
    {"id": "ezreal", "name": "Ezreal", "roles": ["BOT"], "tags": ["poke", "safe_weakside"], "counters": ["jinx"], "synergy": ["leona", "maokai"]},
    {"id": "missfortune", "name": "Miss Fortune", "roles": ["BOT"], "tags": ["lane_prio", "wombo"], "counters": ["xayah"], "synergy": ["rell", "leona", "rumble"]},

    # SUP
    {"id": "rell", "name": "Rell", "roles": ["SUP"], "tags": ["frontline", "engage", "wombo"], "counters": ["nautilus"], "synergy": ["missfortune", "kaisa", "orianna", "aurora"]},
    {"id": "rakan", "name": "Rakan", "roles": ["SUP"], "tags": ["frontline", "engage", "mobility"], "counters": ["leona"], "synergy": ["xayah", "orianna", "yone"]},
    {"id": "nautilus", "name": "Nautilus", "roles": ["SUP"], "tags": ["frontline", "engage", "lockdown"], "counters": ["rakan"], "synergy": ["kaisa", "kalista", "taliyah"]},
    {"id": "braum", "name": "Braum", "roles": ["SUP"], "tags": ["frontline", "anti_dive", "peel"], "counters": ["rell", "leona", "missfortune"], "synergy": ["jinx", "varus"]},
    {"id": "renataglasc", "name": "Renata Glasc", "roles": ["SUP"], "tags": ["anti_dive", "lane_prio"], "counters": ["wukong", "vi", "rell"], "synergy": ["kalista", "varus"]},
    {"id": "leona", "name": "Leona", "roles": ["SUP"], "tags": ["frontline", "engage", "lockdown"], "counters": ["renataglasc"], "synergy": ["missfortune", "ezreal", "kaisa"]},
    {"id": "poppy", "name": "Poppy", "roles": ["SUP", "TOP", "JGL"], "tags": ["frontline", "anti_dash", "peel"], "counters": ["rakan", "ambessa", "kalista", "wukong"], "synergy": ["varus", "jinx"]},
]

_CURATED_MAP = {c["id"]: c for c in _RAW_CHAMPIONS}

CHAMPIONS = []
for _slug, _dd_name in sorted(SLUG_TO_DDRAGON_ID.items()):
    if _slug in _CURATED_MAP:
        _base = _CURATED_MAP[_slug]
    else:
        _base = {
            "id": _slug,
            "name": _dd_name,
            "roles": _EXTRA_ROLE_DEFAULTS.get(_slug, ["MID"]),
            "tags": [],
            "counters": [],
            "synergy": [],
        }
    CHAMPIONS.append(
        {
            **_base,
            "icon": champ_icon_url(_slug),
            "splash": champ_splash_url(_slug),
        }
    )

CHAMP_BY_ID = {c["id"]: c for c in CHAMPIONS}

OPPONENT_PROFILES = {
    "tl_lta": {
        "id": "tl_lta",
        "name": "Team Liquid (LTA Playoffs)",
        "raw_name": "Team Liquid",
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
                    {"id": "skarner", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "sejuani", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "maokai", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "xinzhao", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.35,
            },
            "MID": {
                "player": "APA",
                "picks": [
                    {"id": "taliyah", "games": 7, "wr": 0.71, "tier": "S"},
                    {"id": "azir", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "orianna", "games": 4, "wr": 0.50, "tier": "A"},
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
                    {"id": "renataglasc", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "rakan", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "nautilus", "games": 3, "wr": 0.33, "tier": "B"},
                ],
                "drop_off_wr": 0.40,
            },
        },
        "sample_bo5_history": [
            {"game": 1, "winner": "Cloud9 Kia", "c9_picks": ["gnar", "vi", "ahri", "xayah", "rakan"], "opp_picks": ["ksante", "skarner", "orianna", "varus", "rell"]},
            {"game": 2, "winner": "Team Liquid", "c9_picks": ["jax", "wukong", "viktor", "jinx", "braum"], "opp_picks": ["rumble", "maokai", "taliyah", "kalista", "renataglasc"]},
            {"game": 3, "winner": "Cloud9 Kia", "c9_picks": ["ambessa", "xinzhao", "aurora", "missfortune", "leona"], "opp_picks": ["ornn", "sejuani", "azir", "ezreal", "nautilus"]},
        ],
    }
}

C9_ROSTER_COMFORT = {
    "TOP": {"player": "Thanatos", "champs": ["gnar", "rumble", "jax", "ksante", "ambessa", "renekton", "ornn"]},
    "JGL": {"player": "Blaber", "champs": ["vi", "wukong", "skarner", "xinzhao", "sejuani", "maokai", "nidalee"]},
    "MID": {"player": "Loki", "champs": ["ahri", "aurora", "orianna", "yone", "taliyah", "azir", "viktor"]},
    "BOT": {"player": "Tactical", "champs": ["kaisa", "kalista", "xayah", "missfortune", "jinx", "varus", "ezreal"]},
    "SUP": {"player": "Vulcan", "champs": ["rell", "rakan", "nautilus", "poppy", "braum", "leona", "renataglasc"]},
}
