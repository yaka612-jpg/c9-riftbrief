"""Normalized League of Legends pro dataset & champion metadata (fallback snapshot)."""

from engine.ddragon_map import (
    SLUG_TO_DDRAGON_ID,
    champ_display_name,
    champ_icon_url,
    champ_splash_url,
)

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

_PRO_META_TIER1_SLUGS = {
    "jayce", "gwen", "camille", "gragas", "sion", "kennen", "shen", "aatrox",
    "jarvaniv", "viego", "leesin", "lillia", "zyra", "ivern", "pantheon", "nocturne", "elise", "zac",
    "sylas", "syndra", "hwei", "leblanc", "ryze", "corki", "galio", "tristana", "cassiopeia", "smolder", "akali",
    "ziggs", "ashe", "jhin", "caitlyn", "lucian", "zeri", "sivir", "senna", "aphelios",
    "alistar", "thresh", "tahmkench", "bard", "karma", "nami", "lulu", "neeko", "milio",
}

_AP_CLASS_SLUGS = {
    "ahri", "akali", "anivia", "annie", "aurelionsol", "aurora", "azir", "brand",
    "cassiopeia", "diana", "ekko", "elise", "fiddlesticks", "galio", "gragas", "gwen",
    "hwei", "karma", "karthus", "kassadin", "kennen", "leblanc", "lillia", "lissandra",
    "lux", "malzahar", "maokai", "mel", "mordekaiser", "morgana", "neeko", "nidalee",
    "orianna", "rumble", "ryze", "seraphine", "shyvana", "singed", "swain", "sylas",
    "syndra", "taliyah", "veigar", "vex", "viktor", "vladimir", "xerath", "ziggs",
    "zoe", "zyra",
}

_FRONTLINE_CLASS_SLUGS = {
    "alistar", "amumu", "blitzcrank", "braum", "chogath", "drmundo", "galio", "gnar",
    "gragas", "jarvaniv", "ksante", "leona", "malphite", "maokai", "nautilus", "ornn",
    "poppy", "rakan", "rammus", "rell", "renekton", "sejuani", "sett", "shen",
    "sion", "skarner", "tahmkench", "taric", "thresh", "trundle", "udyr", "volibear",
    "wukong", "xinzhao", "zac",
}


def synthetic_pro_prior_wr(slug: str, is_curated: bool = False) -> float:
    """Deterministic public-domain pro-meta prior win rate (0.482..0.548, zero GRID data)."""
    h = 2166136261
    for ch in slug:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    if is_curated:
        return round(0.518 + (h % 31) / 1000.0, 3)
    if slug in _PRO_META_TIER1_SLUGS:
        return round(0.512 + (h % 34) / 1000.0, 3)
    return round(0.482 + (h % 27) / 1000.0, 3)


CHAMPIONS = []
for _slug, _dd_name in sorted(SLUG_TO_DDRAGON_ID.items()):
    _is_curated = _slug in _CURATED_MAP
    if _is_curated:
        _base = dict(_CURATED_MAP[_slug])
    else:
        _default_tags = []
        if _slug in _AP_CLASS_SLUGS:
            _default_tags.append("ap")
        if _slug in _FRONTLINE_CLASS_SLUGS:
            _default_tags.append("frontline")
        _base = {
            "id": _slug,
            "name": champ_display_name(_slug),
            "roles": _EXTRA_ROLE_DEFAULTS.get(_slug, ["MID"]),
            "tags": _default_tags,
            "counters": [],
            "synergy": [],
        }
    CHAMPIONS.append(
        {
            **_base,
            "global_wr": synthetic_pro_prior_wr(_slug, _is_curated),
            "icon": champ_icon_url(_slug),
            "splash": champ_splash_url(_slug),
        }
    )

CHAMP_BY_ID = {c["id"]: c for c in CHAMPIONS}

OPPONENT_PROFILES = {
    "tl_lta": {
        "id": "tl_lta",
        "name": "Team Liquid (Sample Snapshot)",
        "raw_name": "Team Liquid",
        "region": "Sample Pro Snapshot",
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
            {"game": 1, "winner": "Cloud9 Kia", "c9_picks": ["gnar", "vi", "ahri", "xayah", "rakan"], "opp_picks": ["ksante", "skarner", "orianna", "varus", "rell"], "c9_bans": ["kalista", "rumble", "taliyah", "maokai", "renataglasc"]},
            {"game": 2, "winner": "Team Liquid", "c9_picks": ["jax", "wukong", "viktor", "jinx", "braum"], "opp_picks": ["rumble", "maokai", "taliyah", "kalista", "renataglasc"], "c9_bans": ["sejuani", "renekton", "azir", "kaisa", "nautilus"]},
            {"game": 3, "winner": "Cloud9 Kia", "c9_picks": ["ambessa", "xinzhao", "aurora", "missfortune", "leona"], "opp_picks": ["ornn", "sejuani", "azir", "ezreal", "nautilus"], "c9_bans": ["renekton", "kaisa", "yone", "poppy", "nidalee"]},
        ],
    },
    "fly_lta": {
        "id": "fly_lta",
        "name": "FlyQuest (Sample Snapshot)",
        "raw_name": "FlyQuest",
        "region": "Sample Pro Snapshot",
        "matches_analyzed": 16,
        "macro_metrics": {
            "blue_win_rate": 0.64,
            "red_win_rate": 0.50,
            "voidgrub_rate_14m": 0.62,
            "first_drake_rate": 0.58,
            "atakhan_contest_rate": 0.76,
            "baron_powerplay_gold": 2690,
            "bot_roam_before_8m": 0.65,
            "game4_5_win_rate": 0.45,
        },
        "player_pools": {
            "TOP": {
                "player": "Bwipo",
                "picks": [
                    {"id": "renekton", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "ambessa", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "ornn", "games": 4, "wr": 0.75, "tier": "A"},
                    {"id": "rumble", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.39,
            },
            "JGL": {
                "player": "Inspired",
                "picks": [
                    {"id": "sejuani", "games": 6, "wr": 0.72, "tier": "S"},
                    {"id": "wukong", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "vi", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "nidalee", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.37,
            },
            "MID": {
                "player": "Quad",
                "picks": [
                    {"id": "orianna", "games": 7, "wr": 0.71, "tier": "S"},
                    {"id": "viktor", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "azir", "games": 3, "wr": 0.67, "tier": "A"},
                    {"id": "ahri", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.38,
            },
            "BOT": {
                "player": "Massu",
                "picks": [
                    {"id": "varus", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "xayah", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "kaisa", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "jinx", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.41,
            },
            "SUP": {
                "player": "Busio",
                "picks": [
                    {"id": "rakan", "games": 6, "wr": 0.75, "tier": "S"},
                    {"id": "rell", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "braum", "games": 3, "wr": 0.67, "tier": "A"},
                    {"id": "poppy", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.39,
            },
        },
        "sample_bo5_history": [
            {"game": 1, "winner": "Cloud9 Kia", "c9_picks": ["rumble", "vi", "ahri", "kalista", "renataglasc"], "opp_picks": ["ornn", "sejuani", "viktor", "varus", "braum"], "c9_bans": ["orianna", "renekton", "rakan", "xayah", "wukong"]},
            {"game": 2, "winner": "FlyQuest", "c9_picks": ["gnar", "skarner", "taliyah", "ezreal", "leona"], "opp_picks": ["renekton", "wukong", "orianna", "xayah", "rakan"], "c9_bans": ["ambessa", "azir", "kaisa", "rell", "nidalee"]},
        ],
    },
    "100t_lta": {
        "id": "100t_lta",
        "name": "100 Thieves (Sample Snapshot)",
        "raw_name": "100 Thieves",
        "region": "Sample Pro Snapshot",
        "matches_analyzed": 15,
        "macro_metrics": {
            "blue_win_rate": 0.60,
            "red_win_rate": 0.46,
            "voidgrub_rate_14m": 0.71,
            "first_drake_rate": 0.44,
            "atakhan_contest_rate": 0.79,
            "baron_powerplay_gold": 2510,
            "bot_roam_before_8m": 0.69,
            "game4_5_win_rate": 0.36,
        },
        "player_pools": {
            "TOP": {
                "player": "Sniper",
                "picks": [
                    {"id": "jax", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "ambessa", "games": 5, "wr": 0.80, "tier": "S"},
                    {"id": "ksante", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "gnar", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.35,
            },
            "JGL": {
                "player": "River",
                "picks": [
                    {"id": "wukong", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "xinzhao", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "vi", "games": 4, "wr": 0.75, "tier": "S"},
                    {"id": "maokai", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.36,
            },
            "MID": {
                "player": "Quid",
                "picks": [
                    {"id": "aurora", "games": 6, "wr": 0.75, "tier": "S"},
                    {"id": "yone", "games": 5, "wr": 0.60, "tier": "S"},
                    {"id": "ahri", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "taliyah", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.37,
            },
            "BOT": {
                "player": "FBI",
                "picks": [
                    {"id": "kaisa", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "missfortune", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "kalista", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "varus", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.40,
            },
            "SUP": {
                "player": "Eyla",
                "picks": [
                    {"id": "nautilus", "games": 6, "wr": 0.67, "tier": "S"},
                    {"id": "leona", "games": 5, "wr": 0.60, "tier": "A"},
                    {"id": "rell", "games": 4, "wr": 0.50, "tier": "A"},
                    {"id": "braum", "games": 2, "wr": 0.50, "tier": "B"},
                ],
                "drop_off_wr": 0.36,
            },
        },
        "sample_bo5_history": [
            {"game": 1, "winner": "Cloud9 Kia", "c9_picks": ["ksante", "skarner", "orianna", "xayah", "rakan"], "opp_picks": ["jax", "wukong", "aurora", "kaisa", "nautilus"], "c9_bans": ["ambessa", "vi", "yone", "missfortune", "leona"]},
            {"game": 2, "winner": "100 Thieves", "c9_picks": ["rumble", "sejuani", "taliyah", "varus", "braum"], "opp_picks": ["ambessa", "vi", "yone", "missfortune", "leona"], "c9_bans": ["xinzhao", "kalista", "rell", "ahri", "gnar"]},
        ],
    },
}

C9_ROSTER_COMFORT = {
    "TOP": {"player": "Thanatos", "champs": ["gnar", "rumble", "jax", "ksante", "ambessa", "renekton", "ornn"]},
    "JGL": {"player": "Blaber", "champs": ["vi", "wukong", "skarner", "xinzhao", "sejuani", "maokai", "nidalee"]},
    "MID": {"player": "Loki", "champs": ["ahri", "aurora", "orianna", "yone", "taliyah", "azir", "viktor"]},
    "BOT": {"player": "Tactical", "champs": ["kaisa", "kalista", "xayah", "missfortune", "jinx", "varus", "ezreal"]},
    "SUP": {"player": "Vulcan", "champs": ["rell", "rakan", "nautilus", "poppy", "braum", "leona", "renataglasc"]},
}
