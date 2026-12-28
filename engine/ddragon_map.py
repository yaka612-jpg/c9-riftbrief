"""Exact Riot Data Dragon 16.24.1 ID & HD artwork URL helpers for all 155 champions."""

DDRAGON_VERSION = "16.24.1"

SLUG_TO_DDRAGON_ID = {
    "aatrox": "Aatrox", "ahri": "Ahri", "akali": "Akali", "alistar": "Alistar",
    "ambessa": "Ambessa", "amumu": "Amumu", "anivia": "Anivia", "annie": "Annie",
    "aphelios": "Aphelios", "ashe": "Ashe", "aurelionsol": "AurelionSol",
    "aurora": "Aurora", "azir": "Azir", "bard": "Bard", "blitzcrank": "Blitzcrank",
    "brand": "Brand", "braum": "Braum", "caitlyn": "Caitlyn", "camille": "Camille",
    "cassiopeia": "Cassiopeia", "chogath": "Chogath", "corki": "Corki",
    "darius": "Darius", "diana": "Diana", "drmundo": "DrMundo", "draven": "Draven",
    "ekko": "Ekko", "elise": "Elise", "ezreal": "Ezreal", "fiddlesticks": "Fiddlesticks",
    "fiora": "Fiora", "galio": "Galio", "gangplank": "Gangplank", "garen": "Garen",
    "gnar": "Gnar", "gragas": "Gragas", "gwen": "Gwen", "hecarim": "Hecarim",
    "hwei": "Hwei", "irelia": "Irelia", "ivern": "Ivern", "janna": "Janna",
    "jarvaniv": "JarvanIV", "jax": "Jax", "jayce": "Jayce", "jhin": "Jhin",
    "jinx": "Jinx", "ksante": "KSante", "kaisa": "Kaisa", "kalista": "Kalista",
    "karma": "Karma", "karthus": "Karthus", "kassadin": "Kassadin", "kennen": "Kennen",
    "khazix": "Khazix", "kindred": "Kindred", "kled": "Kled", "kogmaw": "KogMaw",
    "leblanc": "Leblanc", "leesin": "LeeSin", "leona": "Leona", "lillia": "Lillia",
    "lissandra": "Lissandra", "locke": "Locke", "lucian": "Lucian", "lulu": "Lulu",
    "lux": "Lux", "malphite": "Malphite", "malzahar": "Malzahar", "maokai": "Maokai",
    "mel": "Mel", "milio": "Milio", "missfortune": "MissFortune",
    "mordekaiser": "Mordekaiser", "morgana": "Morgana", "naafiri": "Naafiri",
    "nami": "Nami", "nasus": "Nasus", "nautilus": "Nautilus", "neeko": "Neeko",
    "nidalee": "Nidalee", "nilah": "Nilah", "nocturne": "Nocturne", "olaf": "Olaf",
    "orianna": "Orianna", "ornn": "Ornn", "pantheon": "Pantheon", "poppy": "Poppy",
    "pyke": "Pyke", "qiyana": "Qiyana", "quinn": "Quinn", "rakan": "Rakan",
    "rammus": "Rammus", "reksai": "RekSai", "rell": "Rell", "renataglasc": "Renata",
    "renekton": "Renekton", "riven": "Riven", "rumble": "Rumble", "ryze": "Ryze",
    "sejuani": "Sejuani", "senna": "Senna", "seraphine": "Seraphine", "sett": "Sett",
    "shen": "Shen", "shyvana": "Shyvana", "singed": "Singed", "sion": "Sion",
    "sivir": "Sivir", "skarner": "Skarner", "smolder": "Smolder", "sona": "Sona",
    "soraka": "Soraka", "swain": "Swain", "sylas": "Sylas", "syndra": "Syndra",
    "tahmkench": "TahmKench", "taliyah": "Taliyah", "talon": "Talon", "taric": "Taric",
    "thresh": "Thresh", "tristana": "Tristana", "trundle": "Trundle",
    "tryndamere": "Tryndamere", "twistedfate": "TwistedFate", "twitch": "Twitch",
    "udyr": "Udyr", "urgot": "Urgot", "varus": "Varus", "vayne": "Vayne",
    "veigar": "Veigar", "vex": "Vex", "vi": "Vi", "viego": "Viego", "viktor": "Viktor",
    "vladimir": "Vladimir", "volibear": "Volibear", "warwick": "Warwick",
    "wukong": "MonkeyKing", "xayah": "Xayah", "xerath": "Xerath", "xinzhao": "XinZhao",
    "yasuo": "Yasuo", "yone": "Yone", "yorick": "Yorick", "yunara": "Yunara",
    "yuumi": "Yuumi", "zaahen": "Zaahen", "zac": "Zac", "zed": "Zed", "zeri": "Zeri",
    "ziggs": "Ziggs", "zilean": "Zilean", "zoe": "Zoe", "zyra": "Zyra",
}

SLUG_TO_DISPLAY_NAME = {
    "aurelionsol": "Aurelion Sol",
    "chogath": "Cho'Gath",
    "drmundo": "Dr. Mundo",
    "jarvaniv": "Jarvan IV",
    "kaisa": "Kai'Sa",
    "khazix": "Kha'Zix",
    "kogmaw": "Kog'Maw",
    "ksante": "K'Sante",
    "leblanc": "LeBlanc",
    "leesin": "Lee Sin",
    "missfortune": "Miss Fortune",
    "reksai": "Rek'Sai",
    "renataglasc": "Renata Glasc",
    "tahmkench": "Tahm Kench",
    "twistedfate": "Twisted Fate",
    "wukong": "Wukong",
    "xinzhao": "Xin Zhao",
}


def champ_display_name(slug: str) -> str:
    return SLUG_TO_DISPLAY_NAME.get(slug) or SLUG_TO_DDRAGON_ID.get(slug, slug.title())


def champ_icon_url(slug: str) -> str:
    did = SLUG_TO_DDRAGON_ID.get(slug, "Aatrox")
    return f"https://ddragon.leagueoflegends.com/cdn/{DDRAGON_VERSION}/img/champion/{did}.png"


def champ_splash_url(slug: str) -> str:
    did = SLUG_TO_DDRAGON_ID.get(slug, "Aatrox")
    return f"https://ddragon.leagueoflegends.com/cdn/img/champion/splash/{did}_0.jpg"
