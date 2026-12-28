/* Client-side standalone demo engine for static hosting (e.g. GitHub Pages).
 * Activates automatically on GitHub Pages or when the Python server (/api/status) is unreachable.
 * Contains ZERO proprietary GRID dataset files or derived extracts — uses only
 * public Riot Data Dragon 16.24.1 champion metadata and sample demo profiles.
 */
(function () {
  "use strict";

  const ROLES = ["TOP", "JGL", "MID", "BOT", "SUP"];
  const DDRAGON_VERSION = "16.24.1";

  const SLUG_TO_DDRAGON_ID = {
    aatrox: "Aatrox", ahri: "Ahri", akali: "Akali", alistar: "Alistar",
    ambessa: "Ambessa", amumu: "Amumu", anivia: "Anivia", annie: "Annie",
    aphelios: "Aphelios", ashe: "Ashe", aurelionsol: "AurelionSol",
    aurora: "Aurora", azir: "Azir", bard: "Bard", blitzcrank: "Blitzcrank",
    brand: "Brand", braum: "Braum", caitlyn: "Caitlyn", camille: "Camille",
    cassiopeia: "Cassiopeia", chogath: "Chogath", corki: "Corki",
    darius: "Darius", diana: "Diana", drmundo: "DrMundo", draven: "Draven",
    ekko: "Ekko", elise: "Elise", ezreal: "Ezreal", fiddlesticks: "Fiddlesticks",
    fiora: "Fiora", galio: "Galio", gangplank: "Gangplank", garen: "Garen",
    gnar: "Gnar", gragas: "Gragas", gwen: "Gwen", hecarim: "Hecarim",
    hwei: "Hwei", irelia: "Irelia", ivern: "Ivern", janna: "Janna",
    jarvaniv: "JarvanIV", jax: "Jax", jayce: "Jayce", jhin: "Jhin",
    jinx: "Jinx", ksante: "KSante", kaisa: "Kaisa", kalista: "Kalista",
    karma: "Karma", karthus: "Karthus", kassadin: "Kassadin", kennen: "Kennen",
    khazix: "Khazix", kindred: "Kindred", kled: "Kled", kogmaw: "KogMaw",
    leblanc: "Leblanc", leesin: "LeeSin", leona: "Leona", lillia: "Lillia",
    lissandra: "Lissandra", locke: "Locke", lucian: "Lucian", lulu: "Lulu",
    lux: "Lux", malphite: "Malphite", malzahar: "Malzahar", maokai: "Maokai",
    mel: "Mel", milio: "Milio", missfortune: "MissFortune",
    mordekaiser: "Mordekaiser", morgana: "Morgana", naafiri: "Naafiri",
    nami: "Nami", nasus: "Nasus", nautilus: "Nautilus", neeko: "Neeko",
    nidalee: "Nidalee", nilah: "Nilah", nocturne: "Nocturne", olaf: "Olaf",
    orianna: "Orianna", ornn: "Ornn", pantheon: "Pantheon", poppy: "Poppy",
    pyke: "Pyke", qiyana: "Qiyana", quinn: "Quinn", rakan: "Rakan",
    rammus: "Rammus", reksai: "RekSai", rell: "Rell", renataglasc: "Renata",
    renekton: "Renekton", riven: "Riven", rumble: "Rumble", ryze: "Ryze",
    sejuani: "Sejuani", senna: "Senna", seraphine: "Seraphine", sett: "Sett",
    shen: "Shen", shyvana: "Shyvana", singed: "Singed", sion: "Sion",
    sivir: "Sivir", skarner: "Skarner", smolder: "Smolder", sona: "Sona",
    soraka: "Soraka", swain: "Swain", sylas: "Sylas", syndra: "Syndra",
    tahmkench: "TahmKench", taliyah: "Taliyah", talon: "Talon", taric: "Taric",
    thresh: "Thresh", tristana: "Tristana", trundle: "Trundle",
    tryndamere: "Tryndamere", twistedfate: "TwistedFate", twitch: "Twitch",
    udyr: "Udyr", urgot: "Urgot", varus: "Varus", vayne: "Vayne",
    veigar: "Veigar", vex: "Vex", vi: "Vi", viego: "Viego", viktor: "Viktor",
    vladimir: "Vladimir", volibear: "Volibear", warwick: "Warwick",
    wukong: "MonkeyKing", xayah: "Xayah", xerath: "Xerath", xinzhao: "XinZhao",
    yasuo: "Yasuo", yone: "Yone", yorick: "Yorick", yunara: "Yunara",
    yuumi: "Yuumi", zaahen: "Zaahen", zac: "Zac", zed: "Zed", zeri: "Zeri",
    ziggs: "Ziggs", zilean: "Zilean", zoe: "Zoe", zyra: "Zyra"
  };

  const SLUG_TO_DISPLAY_NAME = {
    aurelionsol: "Aurelion Sol",
    chogath: "Cho'Gath",
    drmundo: "Dr. Mundo",
    jarvaniv: "Jarvan IV",
    kaisa: "Kai'Sa",
    khazix: "Kha'Zix",
    kogmaw: "Kog'Maw",
    ksante: "K'Sante",
    leblanc: "LeBlanc",
    leesin: "Lee Sin",
    missfortune: "Miss Fortune",
    reksai: "Rek'Sai",
    renataglasc: "Renata Glasc",
    tahmkench: "Tahm Kench",
    twistedfate: "Twisted Fate",
    wukong: "Wukong",
    xinzhao: "Xin Zhao"
  };

  const EXTRA_ROLE_DEFAULTS = {
    aatrox: ["TOP"], akali: ["MID", "TOP"], alistar: ["SUP"], amumu: ["JGL", "SUP"],
    anivia: ["MID"], annie: ["MID"], aphelios: ["BOT"], ashe: ["BOT", "SUP"],
    aurelionsol: ["MID"], bard: ["SUP"], blitzcrank: ["SUP"], brand: ["SUP", "JGL"],
    caitlyn: ["BOT"], camille: ["TOP"], cassiopeia: ["MID"], chogath: ["TOP", "MID"],
    corki: ["MID", "BOT"], darius: ["TOP"], diana: ["JGL", "MID"], drmundo: ["TOP", "JGL"],
    draven: ["BOT"], ekko: ["JGL", "MID"], elise: ["JGL"], fiddlesticks: ["JGL"],
    fiora: ["TOP"], galio: ["MID", "SUP"], gangplank: ["TOP"], garen: ["TOP"],
    gragas: ["TOP", "JGL"], gwen: ["TOP"], hecarim: ["JGL"], hwei: ["MID", "BOT"],
    irelia: ["TOP", "MID"], ivern: ["JGL"], janna: ["SUP"], jarvaniv: ["JGL"],
    jayce: ["TOP", "MID"], jhin: ["BOT"], karma: ["SUP", "MID"], karthus: ["JGL"],
    kassadin: ["MID"], kennen: ["TOP"], khazix: ["JGL"], kindred: ["JGL"],
    kled: ["TOP"], kogmaw: ["BOT"], leblanc: ["MID"], leesin: ["JGL"],
    lillia: ["JGL"], lissandra: ["MID"], locke: ["JGL", "MID"], lucian: ["BOT"],
    lulu: ["SUP"], lux: ["SUP", "MID"], malphite: ["TOP"], malzahar: ["MID"],
    mel: ["MID", "SUP"], milio: ["SUP"], mordekaiser: ["TOP"], morgana: ["SUP"],
    naafiri: ["JGL", "MID"], nami: ["SUP"], nasus: ["TOP"], neeko: ["SUP", "MID"],
    nilah: ["BOT"], nocturne: ["JGL"], olaf: ["TOP", "JGL"], pantheon: ["JGL", "SUP"],
    pyke: ["SUP"], qiyana: ["JGL", "MID"], quinn: ["TOP"], rammus: ["JGL"],
    reksai: ["JGL"], riven: ["TOP"], ryze: ["MID"], senna: ["BOT", "SUP"],
    seraphine: ["SUP", "BOT"], sett: ["TOP", "SUP"], shen: ["TOP", "SUP"], shyvana: ["JGL"],
    singed: ["TOP"], sion: ["TOP"], sivir: ["BOT"], smolder: ["BOT", "MID"],
    sona: ["SUP"], soraka: ["SUP"], swain: ["SUP", "MID"], sylas: ["MID"],
    syndra: ["MID"], tahmkench: ["SUP", "TOP"], talon: ["MID", "JGL"], taric: ["SUP"],
    thresh: ["SUP"], tristana: ["MID", "BOT"], trundle: ["JGL", "TOP"], tryndamere: ["TOP"],
    twistedfate: ["MID"], twitch: ["BOT"], udyr: ["JGL", "TOP"], urgot: ["TOP"],
    vayne: ["BOT", "TOP"], veigar: ["MID"], vex: ["MID"], viego: ["JGL"],
    vladimir: ["TOP", "MID"], volibear: ["TOP", "JGL"], warwick: ["JGL", "TOP"],
    xerath: ["MID", "SUP"], yasuo: ["MID", "TOP"], yorick: ["TOP"], yunara: ["BOT"],
    yuumi: ["SUP"], zaahen: ["TOP", "JGL"], zac: ["JGL", "TOP"], zed: ["MID", "JGL"],
    zeri: ["BOT"], ziggs: ["BOT", "MID"], zilean: ["SUP", "MID"], zoe: ["MID"],
    zyra: ["JGL", "SUP"]
  };

  const PRO_META_TIER1_SLUGS = new Set([
    "jayce", "gwen", "camille", "gragas", "sion", "kennen", "shen", "aatrox",
    "jarvaniv", "viego", "leesin", "lillia", "zyra", "ivern", "pantheon", "nocturne", "elise", "zac",
    "sylas", "syndra", "hwei", "leblanc", "ryze", "corki", "galio", "tristana", "cassiopeia", "smolder", "akali",
    "ziggs", "ashe", "jhin", "caitlyn", "lucian", "zeri", "sivir", "senna", "aphelios",
    "alistar", "thresh", "tahmkench", "bard", "karma", "nami", "lulu", "neeko", "milio"
  ]);

  const AP_CLASS_SLUGS = new Set([
    "ahri", "akali", "anivia", "annie", "aurelionsol", "aurora", "azir", "brand",
    "cassiopeia", "diana", "ekko", "elise", "fiddlesticks", "galio", "gragas", "gwen",
    "hwei", "karma", "karthus", "kassadin", "kennen", "leblanc", "lillia", "lissandra",
    "lux", "malzahar", "maokai", "mel", "mordekaiser", "morgana", "neeko", "nidalee",
    "orianna", "rumble", "ryze", "seraphine", "shyvana", "singed", "swain", "sylas",
    "syndra", "taliyah", "veigar", "vex", "viktor", "vladimir", "xerath", "ziggs",
    "zoe", "zyra"
  ]);

  const FRONTLINE_CLASS_SLUGS = new Set([
    "alistar", "amumu", "blitzcrank", "braum", "chogath", "drmundo", "galio", "gnar",
    "gragas", "jarvaniv", "ksante", "leona", "malphite", "maokai", "nautilus", "ornn",
    "poppy", "rakan", "rammus", "rell", "renekton", "sejuani", "sett", "shen",
    "sion", "skarner", "tahmkench", "taric", "thresh", "trundle", "udyr", "volibear",
    "wukong", "xinzhao", "zac"
  ]);

  const CURATED_CHAMPIONS = [
    { id: "ksante", name: "K'Sante", roles: ["TOP"], tags: ["frontline", "peel"], counters: ["jax", "gnar"], synergy: ["vi", "orianna", "jinx"] },
    { id: "rumble", name: "Rumble", roles: ["TOP"], tags: ["ap", "grub_prio", "teamfight"], counters: ["ksante", "renekton"], synergy: ["vi", "missfortune"] },
    { id: "jax", name: "Jax", roles: ["TOP"], tags: ["sidelane", "skirmish"], counters: ["renekton"], synergy: ["sejuani", "ahri"] },
    { id: "renekton", name: "Renekton", roles: ["TOP"], tags: ["frontline", "grub_prio", "dive"], counters: ["ambessa"], synergy: ["nidalee", "sejuani", "taliyah"] },
    { id: "gnar", name: "Gnar", roles: ["TOP"], tags: ["frontline", "sidelane", "teamfight"], counters: ["ornn"], synergy: ["vi", "orianna"] },
    { id: "ambessa", name: "Ambessa", roles: ["TOP"], tags: ["dive", "skirmish"], counters: ["gnar", "aurora"], synergy: ["sejuani", "yone"] },
    { id: "ornn", name: "Ornn", roles: ["TOP"], tags: ["frontline", "scaling", "teamfight"], counters: ["renekton"], synergy: ["jinx", "azir", "viktor"] },
    { id: "vi", name: "Vi", roles: ["JGL"], tags: ["dive", "lockdown"], counters: ["ahri"], synergy: ["ahri", "orianna", "ambessa"] },
    { id: "sejuani", name: "Sejuani", roles: ["JGL"], tags: ["frontline", "melee_enable"], counters: ["wukong"], synergy: ["jax", "yone", "renekton"] },
    { id: "skarner", name: "Skarner", roles: ["JGL"], tags: ["frontline", "grub_prio", "pick"], counters: ["vi", "xinzhao"], synergy: ["orianna", "kalista"] },
    { id: "wukong", name: "Wukong", roles: ["JGL"], tags: ["frontline", "dive", "teamfight"], counters: ["maokai"], synergy: ["orianna", "rumble"] },
    { id: "xinzhao", name: "Xin Zhao", roles: ["JGL"], tags: ["frontline", "grub_prio", "skirmish"], counters: ["sejuani"], synergy: ["orianna", "taliyah"] },
    { id: "maokai", name: "Maokai", roles: ["JGL", "SUP"], tags: ["ap", "frontline", "objective_zone"], counters: ["vi"], synergy: ["ezreal", "varus"] },
    { id: "nidalee", name: "Nidalee", roles: ["JGL"], tags: ["ap", "grub_prio", "poke"], counters: ["maokai"], synergy: ["renekton"] },
    { id: "azir", name: "Azir", roles: ["MID"], tags: ["ap", "scaling", "teamfight"], counters: ["orianna", "viktor"], synergy: ["ornn", "sejuani", "xayah"] },
    { id: "ahri", name: "Ahri", roles: ["MID"], tags: ["ap", "pick", "skirmish"], counters: ["taliyah", "yone"], synergy: ["vi", "wukong"] },
    { id: "orianna", name: "Orianna", roles: ["MID"], tags: ["ap", "teamfight"], counters: ["viktor"], synergy: ["vi", "wukong", "skarner", "gnar"] },
    { id: "taliyah", name: "Taliyah", roles: ["MID"], tags: ["ap", "roam", "anti_dash"], counters: ["ambessa", "kalista", "vi"], synergy: ["renekton", "xinzhao", "nautilus"] },
    { id: "yone", name: "Yone", roles: ["MID", "TOP"], tags: ["ad", "dive", "scaling"], counters: ["orianna"], synergy: ["sejuani", "rell", "maokai"] },
    { id: "aurora", name: "Aurora", roles: ["MID", "TOP"], tags: ["ap", "dive", "teamfight"], counters: ["azir"], synergy: ["wukong", "vi", "rell"] },
    { id: "viktor", name: "Viktor", roles: ["MID"], tags: ["ap", "scaling", "zone"], counters: ["ahri"], synergy: ["ornn", "maokai"] },
    { id: "kalista", name: "Kalista", roles: ["BOT"], tags: ["grub_prio", "drake_secure"], counters: ["ezreal", "xayah"], synergy: ["renataglasc", "rell", "nautilus"] },
    { id: "varus", name: "Varus", roles: ["BOT"], tags: ["poke", "pick", "lane_prio"], counters: ["kalista", "kaisa"], synergy: ["maokai", "braum", "rell"] },
    { id: "xayah", name: "Xayah", roles: ["BOT"], tags: ["anti_dive", "scaling"], counters: ["vi", "wukong", "kaisa"], synergy: ["rakan", "ornn"] },
    { id: "kaisa", name: "Kai'Sa", roles: ["BOT"], tags: ["dive", "scaling"], counters: ["ezreal"], synergy: ["nautilus", "rell", "vi"] },
    { id: "jinx", name: "Jinx", roles: ["BOT"], tags: ["scaling", "teamfight"], counters: ["varus"], synergy: ["braum", "ornn", "ksante"] },
    { id: "ezreal", name: "Ezreal", roles: ["BOT"], tags: ["poke", "safe_weakside"], counters: ["jinx"], synergy: ["leona", "maokai"] },
    { id: "missfortune", name: "Miss Fortune", roles: ["BOT"], tags: ["lane_prio", "wombo"], counters: ["xayah"], synergy: ["rell", "leona", "rumble"] },
    { id: "rell", name: "Rell", roles: ["SUP"], tags: ["frontline", "engage", "wombo"], counters: ["nautilus"], synergy: ["missfortune", "kaisa", "orianna", "aurora"] },
    { id: "rakan", name: "Rakan", roles: ["SUP"], tags: ["frontline", "engage", "mobility"], counters: ["leona"], synergy: ["xayah", "orianna", "yone"] },
    { id: "nautilus", name: "Nautilus", roles: ["SUP"], tags: ["frontline", "engage", "lockdown"], counters: ["rakan"], synergy: ["kaisa", "kalista", "taliyah"] },
    { id: "braum", name: "Braum", roles: ["SUP"], tags: ["frontline", "anti_dive", "peel"], counters: ["rell", "leona", "missfortune"], synergy: ["jinx", "varus"] },
    { id: "renataglasc", name: "Renata Glasc", roles: ["SUP"], tags: ["anti_dive", "lane_prio"], counters: ["wukong", "vi", "rell"], synergy: ["kalista", "varus"] },
    { id: "leona", name: "Leona", roles: ["SUP"], tags: ["frontline", "engage", "lockdown"], counters: ["renataglasc"], synergy: ["missfortune", "ezreal", "kaisa"] },
    { id: "poppy", name: "Poppy", roles: ["SUP", "TOP", "JGL"], tags: ["frontline", "anti_dash", "peel"], counters: ["rakan", "ambessa", "kalista", "wukong"], synergy: ["varus", "jinx"] }
  ];

  function champIconUrl(slug) {
    const did = SLUG_TO_DDRAGON_ID[slug] || "Aatrox";
    return `https://ddragon.leagueoflegends.com/cdn/${DDRAGON_VERSION}/img/champion/${did}.png`;
  }
  function champSplashUrl(slug) {
    const did = SLUG_TO_DDRAGON_ID[slug] || "Aatrox";
    return `https://ddragon.leagueoflegends.com/cdn/img/champion/splash/${did}_0.jpg`;
  }

  function syntheticProPriorWr(slug, isCurated) {
    let h = 2166136261 >>> 0;
    for (let i = 0; i < slug.length; i++) {
      h = Math.imul(h ^ slug.charCodeAt(i), 16777619) >>> 0;
    }
    if (isCurated) return Number((0.518 + (h % 31) / 1000).toFixed(3));
    if (PRO_META_TIER1_SLUGS.has(slug)) return Number((0.512 + (h % 34) / 1000).toFixed(3));
    return Number((0.482 + (h % 27) / 1000).toFixed(3));
  }

  const CURATED_MAP = {};
  CURATED_CHAMPIONS.forEach(c => { CURATED_MAP[c.id] = c; });

  const CHAMPIONS = Object.keys(SLUG_TO_DDRAGON_ID).sort().map(slug => {
    const isCurated = Boolean(CURATED_MAP[slug]);
    let base;
    if (isCurated) {
      base = Object.assign({}, CURATED_MAP[slug]);
    } else {
      const defaultTags = [];
      if (AP_CLASS_SLUGS.has(slug)) defaultTags.push("ap");
      if (FRONTLINE_CLASS_SLUGS.has(slug)) defaultTags.push("frontline");
      base = {
        id: slug,
        name: SLUG_TO_DISPLAY_NAME[slug] || SLUG_TO_DDRAGON_ID[slug],
        roles: EXTRA_ROLE_DEFAULTS[slug] || ["MID"],
        tags: defaultTags,
        counters: [],
        synergy: []
      };
    }
    return Object.assign({}, base, {
      global_wr: syntheticProPriorWr(slug, isCurated),
      icon: champIconUrl(slug),
      splash: champSplashUrl(slug)
    });
  });

  const CHAMP_BY_ID = {};
  CHAMPIONS.forEach(c => { CHAMP_BY_ID[c.id] = c; });

  const SORTED_META_CHAMPS = CHAMPIONS.slice().sort((a, b) => (b.global_wr - a.global_wr) || a.id.localeCompare(b.id));

  const C9_ROSTER_COMFORT = {
    TOP: { player: "Thanatos", champs: ["gnar", "rumble", "jax", "ksante", "ambessa", "renekton", "ornn"] },
    JGL: { player: "Blaber", champs: ["vi", "wukong", "skarner", "xinzhao", "sejuani", "maokai", "nidalee"] },
    MID: { player: "Loki", champs: ["ahri", "aurora", "orianna", "yone", "taliyah", "azir", "viktor"] },
    BOT: { player: "Tactical", champs: ["kaisa", "kalista", "xayah", "missfortune", "jinx", "varus", "ezreal"] },
    SUP: { player: "Vulcan", champs: ["rell", "rakan", "nautilus", "poppy", "braum", "leona", "renataglasc"] }
  };

  const OPPONENT_PROFILES = {
    tl_lta: {
      id: "tl_lta",
      name: "Team Liquid (Sample Snapshot)",
      raw_name: "Team Liquid",
      region: "Sample Pro Snapshot",
      matches_analyzed: 18,
      macro_metrics: {
        blue_win_rate: 0.67, red_win_rate: 0.44, voidgrub_rate_14m: 0.78, first_drake_rate: 0.36,
        atakhan_contest_rate: 0.82, baron_powerplay_gold: 2840, bot_roam_before_8m: 0.74, game4_5_win_rate: 0.33
      },
      player_pools: {
        TOP: { player: "Impact", drop_off_wr: 0.38, picks: [{ id: "rumble", games: 7, wr: 0.71, tier: "S" }, { id: "ksante", games: 6, wr: 0.67, tier: "S" }, { id: "renekton", games: 3, wr: 0.66, tier: "A" }, { id: "ornn", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "UmTi", drop_off_wr: 0.35, picks: [{ id: "skarner", games: 6, wr: 0.67, tier: "S" }, { id: "sejuani", games: 5, wr: 0.60, tier: "S" }, { id: "maokai", games: 4, wr: 0.75, tier: "S" }, { id: "xinzhao", games: 3, wr: 0.33, tier: "B" }] },
        MID: { player: "APA", drop_off_wr: 0.36, picks: [{ id: "taliyah", games: 7, wr: 0.71, tier: "S" }, { id: "azir", games: 4, wr: 0.50, tier: "A" }, { id: "orianna", games: 4, wr: 0.50, tier: "A" }, { id: "yone", games: 3, wr: 0.33, tier: "B" }] },
        BOT: { player: "Yeon", drop_off_wr: 0.48, picks: [{ id: "kalista", games: 6, wr: 0.83, tier: "S" }, { id: "varus", games: 5, wr: 0.60, tier: "A" }, { id: "kaisa", games: 4, wr: 0.75, tier: "S" }, { id: "ezreal", games: 3, wr: 0.67, tier: "A" }] },
        SUP: { player: "CoreJJ", drop_off_wr: 0.40, picks: [{ id: "rell", games: 6, wr: 0.67, tier: "S" }, { id: "renataglasc", games: 5, wr: 0.80, tier: "S" }, { id: "rakan", games: 4, wr: 0.50, tier: "A" }, { id: "nautilus", games: 3, wr: 0.33, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["gnar", "vi", "ahri", "xayah", "rakan"], opp_picks: ["ksante", "skarner", "orianna", "varus", "rell"], c9_bans: ["kalista", "rumble", "taliyah", "maokai", "renataglasc"] },
        { game: 2, winner: "Team Liquid", c9_picks: ["jax", "wukong", "viktor", "jinx", "braum"], opp_picks: ["rumble", "maokai", "taliyah", "kalista", "renataglasc"], c9_bans: ["sejuani", "renekton", "azir", "kaisa", "nautilus"] },
        { game: 3, winner: "Cloud9 Kia", c9_picks: ["ambessa", "xinzhao", "aurora", "missfortune", "leona"], opp_picks: ["ornn", "sejuani", "azir", "ezreal", "nautilus"], c9_bans: ["renekton", "kaisa", "yone", "poppy", "nidalee"] }
      ]
    },
    fly_lta: {
      id: "fly_lta",
      name: "FlyQuest (Sample Snapshot)",
      raw_name: "FlyQuest",
      region: "Sample Pro Snapshot",
      matches_analyzed: 16,
      macro_metrics: {
        blue_win_rate: 0.64, red_win_rate: 0.50, voidgrub_rate_14m: 0.62, first_drake_rate: 0.58,
        atakhan_contest_rate: 0.76, baron_powerplay_gold: 2690, bot_roam_before_8m: 0.65, game4_5_win_rate: 0.45
      },
      player_pools: {
        TOP: { player: "Bwipo", drop_off_wr: 0.39, picks: [{ id: "renekton", games: 6, wr: 0.67, tier: "S" }, { id: "ambessa", games: 5, wr: 0.60, tier: "S" }, { id: "ornn", games: 4, wr: 0.75, tier: "A" }, { id: "rumble", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "Inspired", drop_off_wr: 0.37, picks: [{ id: "sejuani", games: 6, wr: 0.72, tier: "S" }, { id: "wukong", games: 5, wr: 0.60, tier: "S" }, { id: "vi", games: 4, wr: 0.50, tier: "A" }, { id: "nidalee", games: 2, wr: 0.50, tier: "B" }] },
        MID: { player: "Quad", drop_off_wr: 0.38, picks: [{ id: "orianna", games: 7, wr: 0.71, tier: "S" }, { id: "viktor", games: 5, wr: 0.60, tier: "S" }, { id: "azir", games: 3, wr: 0.67, tier: "A" }, { id: "ahri", games: 2, wr: 0.50, tier: "B" }] },
        BOT: { player: "Massu", drop_off_wr: 0.41, picks: [{ id: "varus", games: 6, wr: 0.67, tier: "S" }, { id: "xayah", games: 5, wr: 0.80, tier: "S" }, { id: "kaisa", games: 4, wr: 0.50, tier: "A" }, { id: "jinx", games: 2, wr: 0.50, tier: "B" }] },
        SUP: { player: "Busio", drop_off_wr: 0.39, picks: [{ id: "rakan", games: 6, wr: 0.75, tier: "S" }, { id: "rell", games: 5, wr: 0.60, tier: "A" }, { id: "braum", games: 3, wr: 0.67, tier: "A" }, { id: "poppy", games: 2, wr: 0.50, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["rumble", "vi", "ahri", "kalista", "renataglasc"], opp_picks: ["ornn", "sejuani", "viktor", "varus", "braum"], c9_bans: ["orianna", "renekton", "rakan", "xayah", "wukong"] },
        { game: 2, winner: "FlyQuest", c9_picks: ["gnar", "skarner", "taliyah", "ezreal", "leona"], opp_picks: ["renekton", "wukong", "orianna", "xayah", "rakan"], c9_bans: ["ambessa", "azir", "kaisa", "rell", "nidalee"] }
      ]
    },
    "100t_lta": {
      id: "100t_lta",
      name: "100 Thieves (Sample Snapshot)",
      raw_name: "100 Thieves",
      region: "Sample Pro Snapshot",
      matches_analyzed: 15,
      macro_metrics: {
        blue_win_rate: 0.60, red_win_rate: 0.46, voidgrub_rate_14m: 0.71, first_drake_rate: 0.44,
        atakhan_contest_rate: 0.79, baron_powerplay_gold: 2510, bot_roam_before_8m: 0.69, game4_5_win_rate: 0.36
      },
      player_pools: {
        TOP: { player: "Sniper", drop_off_wr: 0.35, picks: [{ id: "jax", games: 6, wr: 0.67, tier: "S" }, { id: "ambessa", games: 5, wr: 0.80, tier: "S" }, { id: "ksante", games: 4, wr: 0.50, tier: "A" }, { id: "gnar", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "River", drop_off_wr: 0.36, picks: [{ id: "wukong", games: 6, wr: 0.67, tier: "S" }, { id: "xinzhao", games: 5, wr: 0.60, tier: "A" }, { id: "vi", games: 4, wr: 0.75, tier: "S" }, { id: "maokai", games: 2, wr: 0.50, tier: "B" }] },
        MID: { player: "Quid", drop_off_wr: 0.37, picks: [{ id: "aurora", games: 6, wr: 0.75, tier: "S" }, { id: "yone", games: 5, wr: 0.60, tier: "S" }, { id: "ahri", games: 4, wr: 0.50, tier: "A" }, { id: "taliyah", games: 2, wr: 0.50, tier: "B" }] },
        BOT: { player: "FBI", drop_off_wr: 0.40, picks: [{ id: "kaisa", games: 6, wr: 0.67, tier: "S" }, { id: "missfortune", games: 5, wr: 0.60, tier: "A" }, { id: "kalista", games: 4, wr: 0.50, tier: "A" }, { id: "varus", games: 2, wr: 0.50, tier: "B" }] },
        SUP: { player: "Eyla", drop_off_wr: 0.36, picks: [{ id: "nautilus", games: 6, wr: 0.67, tier: "S" }, { id: "leona", games: 5, wr: 0.60, tier: "A" }, { id: "rell", games: 4, wr: 0.50, tier: "A" }, { id: "braum", games: 2, wr: 0.50, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["ksante", "skarner", "orianna", "xayah", "rakan"], opp_picks: ["jax", "wukong", "aurora", "kaisa", "nautilus"], c9_bans: ["ambessa", "vi", "yone", "missfortune", "leona"] },
        { game: 2, winner: "100 Thieves", c9_picks: ["rumble", "sejuani", "taliyah", "varus", "braum"], opp_picks: ["ambessa", "vi", "yone", "missfortune", "leona"], c9_bans: ["xinzhao", "kalista", "rell", "ahri", "gnar"] }
      ]
    }
  };

  const PRO_DRAFT_SEQUENCE = [
    ["BLUE", "BAN", "Ban Phase 1"], ["RED", "BAN", "Ban Phase 1"],
    ["BLUE", "BAN", "Ban Phase 1"], ["RED", "BAN", "Ban Phase 1"],
    ["BLUE", "BAN", "Ban Phase 1"], ["RED", "BAN", "Ban Phase 1"],
    ["BLUE", "PICK", "Pick Phase 1 • B1"], ["RED", "PICK", "Pick Phase 1 • R1"],
    ["RED", "PICK", "Pick Phase 1 • R2"], ["BLUE", "PICK", "Pick Phase 1 • B2"],
    ["BLUE", "PICK", "Pick Phase 1 • B3"], ["RED", "PICK", "Pick Phase 1 • R3"],
    ["RED", "BAN", "Ban Phase 2"], ["BLUE", "BAN", "Ban Phase 2"],
    ["RED", "BAN", "Ban Phase 2"], ["BLUE", "BAN", "Ban Phase 2"],
    ["RED", "PICK", "Pick Phase 2 • R4"], ["BLUE", "PICK", "Pick Phase 2 • B4"],
    ["BLUE", "PICK", "Pick Phase 2 • B5"], ["RED", "PICK", "Pick Phase 2 • R5"]
  ];

  function pyRound(val) {
    const fl = Math.floor(val);
    const diff = val - fl;
    if (diff === 0.5) {
      return fl % 2 === 0 ? fl : fl + 1;
    }
    return Math.round(val);
  }

  function shrunkWr(rawWr, games, globalWr = 0.51) {
    return (rawWr * games + 2.5 * globalWr) / (games + 2.5);
  }

  function dedupValidIds(rawIds) {
    if (!Array.isArray(rawIds)) return [];
    const out = [];
    const seen = new Set();
    rawIds.forEach(item => {
      const cid = item != null ? String(item) : "";
      if (CHAMP_BY_ID[cid] && !seen.has(cid)) {
        out.push(cid);
        seen.add(cid);
      }
    });
    return out;
  }

  function sanitizePreviousGames(previousGames) {
    if (!Array.isArray(previousGames)) return [];
    const cleaned = [];
    previousGames.forEach(g => {
      if (!g || typeof g !== "object" || Array.isArray(g)) return;
      const gnum = (Number.isInteger(g.game) && g.game > 0) ? g.game : (cleaned.length + 1);
      const entry = {
        game: gnum,
        c9_picks: dedupValidIds(g.c9_picks),
        opp_picks: dedupValidIds(g.opp_picks),
        c9_bans: dedupValidIds(g.c9_bans),
        bans: dedupValidIds(g.bans)
      };
      if (g.winner) entry.winner = String(g.winner);
      if (g.patch) entry.patch = String(g.patch);
      if (g.synthesized) entry.synthesized = true;
      cleaned.push(entry);
    });
    return cleaned;
  }

  function remainingMatchesPhrase(mNum, totalMatches) {
    if (mNum >= totalMatches) return "";
    if (mNum + 1 === totalMatches) return `Match ${totalMatches}`;
    return `Matches ${mNum + 1}–${totalMatches}`;
  }

  function buildComfortAndThreatLookups(c9Pools, oppPools) {
    const c9Lookup = {};
    ROLES.forEach(r => {
      const player = c9Pools[r]?.player || `C9 ${r}`;
      (c9Pools[r]?.picks || []).forEach(p => {
        if (!CHAMP_BY_ID[p.id]) return;
        const gWr = CHAMP_BY_ID[p.id].global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        if (!c9Lookup[p.id] || est > c9Lookup[p.id].wr) {
          c9Lookup[p.id] = { player, wr: est, games: p.games };
        }
      });
    });

    const oppLookup = {};
    const oppBestRaw = {};
    ROLES.forEach(r => {
      const player = oppPools[r]?.player || r;
      (oppPools[r]?.picks || []).forEach(p => {
        if (!CHAMP_BY_ID[p.id]) return;
        const gWr = CHAMP_BY_ID[p.id].global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        if (oppBestRaw[p.id] === undefined || est > oppBestRaw[p.id]) {
          oppBestRaw[p.id] = est;
          oppLookup[p.id] = { role: r, player, wr_pct: pyRound(est * 100) };
        }
      });
    });

    return { c9Lookup, oppLookup };
  }

  function computeFearlessLockedMap(previousGames, sideFilter) {
    const map = {};
    sanitizePreviousGames(previousGames).forEach((g, idx) => {
      const gTag = `G${g.game || idx + 1}`;
      let seq = [];
      if (sideFilter === "C9") seq = g.c9_picks;
      else if (sideFilter === "OPP") seq = g.opp_picks;
      else seq = g.c9_picks.concat(g.opp_picks);
      seq.forEach(cid => {
        if (CHAMP_BY_ID[cid] && !map[cid]) map[cid] = gTag;
      });
    });
    return map;
  }

  function assignPicksToRoles(pickedIds, teamPools) {
    const valid = [];
    const seen = new Set();
    (pickedIds || []).forEach(cid => {
      if (CHAMP_BY_ID[cid] && !seen.has(cid) && valid.length < 5) {
        valid.push(cid);
        seen.add(cid);
      }
    });
    if (!valid.length) return {};

    const poolGames = {};
    if (teamPools) {
      ROLES.forEach(r => {
        poolGames[r] = {};
        ((teamPools[r] && teamPools[r].picks) || []).forEach(p => {
          if (p.id) poolGames[r][p.id] = p.games || 1;
        });
      });
    }

    let bestPerm = null;
    let bestScore = -1e9;
    function searchPerm(idx, usedMask, currentPerm, currentScore) {
      if (idx === valid.length) {
        if (currentScore > bestScore) {
          bestScore = currentScore;
          bestPerm = currentPerm.slice();
        }
        return;
      }
      const cid = valid[idx];
      const cRoles = CHAMP_BY_ID[cid].roles || ["MID"];
      for (let rIdx = 0; rIdx < ROLES.length; rIdx++) {
        if (usedMask & (1 << rIdx)) continue;
        const r = ROLES[rIdx];
        const pg = (poolGames[r] && poolGames[r][cid]) || 0;
        const pos = cRoles.indexOf(r);
        let sc = 5;
        if (pg > 0 && pos >= 0) sc = 110 + Math.min(pg, 20) - pos * 3;
        else if (pg > 0) sc = 85 + Math.min(pg, 20);
        else if (pos >= 0) sc = 60 - pos * 4;
        currentPerm.push(r);
        searchPerm(idx + 1, usedMask | (1 << rIdx), currentPerm, currentScore + sc);
        currentPerm.pop();
      }
    }
    searchPerm(0, 0, [], 0);

    const slotToCid = {};
    if (bestPerm) {
      valid.forEach((cid, i) => { slotToCid[bestPerm[i]] = cid; });
    }
    return slotToCid;
  }

  function buildC9Pools() {
    const out = {};
    ROLES.forEach(r => {
      out[r] = {
        player: C9_ROSTER_COMFORT[r].player,
        drop_off_wr: 0.42,
        picks: C9_ROSTER_COMFORT[r].champs.map((cid, i) => ({
          id: cid,
          games: 8 - i,
          wr: Number((0.73 - i * 0.03).toFixed(2)),
          tier: i < 2 ? "S" : "A"
        }))
      };
    });
    return out;
  }

  function buildMacroScoutingBrief(oppId) {
    const prof = OPPONENT_PROFILES[oppId] || OPPONENT_PROFILES.tl_lta;
    const mm = prof.macro_metrics || {};
    const grubPct = pyRound((mm.voidgrub_rate_14m || 0.70) * 100);
    const drakePct = pyRound((mm.first_drake_rate || 0.42) * 100);
    const roamPct = pyRound((mm.bot_roam_before_8m || 0.68) * 100);
    const ataPct = pyRound((mm.atakhan_contest_rate || 0.78) * 100);
    const baronGold = Math.trunc(mm.baron_powerplay_gold || 2680);
    const bluePct = pyRound((mm.blue_win_rate || 0.63) * 100);
    const redPct = pyRound((mm.red_win_rate || 0.47) * 100);
    const deepPct = pyRound((mm.game4_5_win_rate || 0.38) * 100);
    return {
      source: "standalone_web_demo",
      opponent_id: prof.id,
      opponent_name: prof.name,
      matches_analyzed: prof.matches_analyzed,
      telemetry_games: prof.matches_analyzed,
      headline_bullets: [
        {
          label: "Early River & Objectives",
          detail: `14m Voidgrub control ${grubPct}% vs 1st Drake ${drakePct}% • Support roam before 8:00 in ${roamPct}% of games.`
        },
        {
          label: "Cloud9 Kia Counter-Call",
          detail: grubPct >= drakePct + 10
            ? "Contest 6:00 top river with Mid/Jungle push or trade early bot plates and 1st Drake."
            : "Establish early bot-river vision to block Drake stacking and take free Voidgrubs."
        },
        {
          label: "Mid-Game Objective Habits",
          detail: `20:00 river objective contest rate ${ataPct}% • Average Baron power-play +${baronGold} gold.`
        },
        {
          label: "Side Split & Bo5 Stamina",
          detail: `Blue side ${bluePct}% vs Red side ${redPct}% • Games 4–5 Fearless win rate drops to ${deepPct}%.`
        }
      ]
    };
  }

  function planUpcomingMatchAlloc(mNum, burnedC9, burnedOpp, c9Pools, oppPools) {
    const roleVuln = ROLES.map(r => {
      const remSa = oppPools[r].picks.filter(p => (p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id) && CHAMP_BY_ID[p.id]);
      const topWr = remSa.length ? remSa[0].wr : oppPools[r].drop_off_wr;
      return { count: remSa.length, topWr, role: r };
    }).sort((a, b) => (a.count - b.count) || (b.topWr - a.topWr) || a.role.localeCompare(b.role));
    const chokeRole = roleVuln[0].role;
    const chokePlayer = oppPools[chokeRole].player;

    const matchPicks = [];
    const matchPickIds = new Set();
    const oppSaAll = new Set();
    ROLES.forEach(r => oppPools[r].picks.forEach(p => {
      if ((p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id)) oppSaAll.add(p.id);
    }));

    ROLES.forEach(r => {
      const cands = c9Pools[r].picks.map(p => Object.assign({}, p, { primary: true }));
      const known = new Set(cands.map(p => p.id));
      SORTED_META_CHAMPS.forEach(c => {
        if (c.roles.includes(r) && !known.has(c.id)) {
          cands.push({ id: c.id, games: 2, wr: c.global_wr || 0.51, tier: "B", primary: c.roles[0] === r });
        }
      });
      let best = null;
      cands.forEach(p => {
        if (burnedC9.has(p.id) || matchPickIds.has(p.id) || !CHAMP_BY_ID[p.id]) return;
        const gWr = CHAMP_BY_ID[p.id].global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        const stealBoost = oppSaAll.has(p.id) ? 0.06 : 0;
        const roleFit = p.primary ? 0 : -0.018;
        const val = est + stealBoost + roleFit;
        if (!best || val > best.val) {
          best = { val, cid: p.id, wr_pct: pyRound(est * 100) };
        }
      });
      if (best) {
        matchPickIds.add(best.cid);
        matchPicks.push({
          id: best.cid, name: CHAMP_BY_ID[best.cid].name, role: r,
          player: c9Pools[r].player, icon: CHAMP_BY_ID[best.cid].icon, wr_pct: best.wr_pct
        });
      }
    });

    const banPool = [];
    ROLES.forEach(r => {
      const rem = oppPools[r].picks.filter(p => !burnedOpp.has(p.id) && !matchPickIds.has(p.id) && CHAMP_BY_ID[p.id]);
      const saCnt = rem.filter(p => p.tier === "S" || p.tier === "A").length;
      rem.forEach(p => {
        const gWr = CHAMP_BY_ID[p.id].global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        const boost = (r === chokeRole && saCnt <= 2) ? 0.14 : (saCnt === 1 ? 0.08 : 0);
        banPool.push({ val: est + boost, cid: p.id, role: r, wr_pct: pyRound(est * 100) });
      });
    });
    banPool.sort((a, b) => (b.val - a.val) || b.cid.localeCompare(a.cid));

    const matchBans = [];
    const matchBanIds = new Set();
    for (const b of banPool) {
      if (!matchBanIds.has(b.cid) && !matchPickIds.has(b.cid)) {
        matchBans.push({ id: b.cid, name: CHAMP_BY_ID[b.cid].name, role: b.role, icon: CHAMP_BY_ID[b.cid].icon, wr_pct: b.wr_pct });
        matchBanIds.add(b.cid);
      }
      if (matchBans.length === 5) break;
    }
    if (matchBans.length < 5) {
      for (const c of SORTED_META_CHAMPS) {
        if (!burnedOpp.has(c.id) && !matchPickIds.has(c.id) && !matchBanIds.has(c.id)) {
          matchBans.push({ id: c.id, name: c.name, role: c.roles[0], icon: c.icon, wr_pct: pyRound((c.global_wr || 0.51) * 100) });
          matchBanIds.add(c.id);
        }
        if (matchBans.length === 5) break;
      }
    }

    const simOppList = [];
    const simOppIds = new Set();
    ROLES.forEach(r => {
      let chosenOpp = null;
      for (const p of oppPools[r].picks) {
        if (CHAMP_BY_ID[p.id] && !burnedOpp.has(p.id) && !matchBanIds.has(p.id) && !matchPickIds.has(p.id) && !simOppIds.has(p.id)) {
          chosenOpp = p.id;
          break;
        }
      }
      if (!chosenOpp) {
        for (const c of SORTED_META_CHAMPS) {
          if (c.roles.includes(r) && !burnedOpp.has(c.id) && !matchBanIds.has(c.id) && !matchPickIds.has(c.id) && !simOppIds.has(c.id)) {
            chosenOpp = c.id;
            break;
          }
        }
      }
      if (chosenOpp) {
        simOppIds.add(chosenOpp);
        simOppList.push(chosenOpp);
      }
    });

    return { chokeRole, chokePlayer, matchPicks, matchPickIds, matchBans, matchBanIds, simOppList, simOppIds };
  }

  function synthesizePriorGames(cleanPrev, targetPrevCount, c9Pools, oppPools, isSoft) {
    const out = cleanPrev.slice(0, targetPrevCount).map((g, idx) => Object.assign({}, g, { game: idx + 1 }));
    if (out.length >= targetPrevCount) return out;

    const burnedC9 = new Set();
    const burnedOpp = new Set();
    out.forEach(g => {
      const c9P = (g.c9_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      const oppP = (g.opp_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      if (isSoft) {
        c9P.forEach(c => burnedC9.add(c));
        oppP.forEach(c => burnedOpp.add(c));
      } else {
        c9P.concat(oppP).forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
      }
    });

    for (let mNum = out.length + 1; mNum <= targetPrevCount; mNum++) {
      const alloc = planUpcomingMatchAlloc(mNum, burnedC9, burnedOpp, c9Pools, oppPools);
      const c9P = alloc.matchPicks.map(p => p.id);
      const oppP = alloc.simOppList;
      const c9B = alloc.matchBans.map(b => b.id);
      if (isSoft) {
        c9P.forEach(c => burnedC9.add(c));
        oppP.forEach(c => burnedOpp.add(c));
      } else {
        c9P.concat(oppP).forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
      }
      out.push({
        game: mNum,
        synthesized: true,
        c9_picks: c9P,
        opp_picks: oppP,
        c9_bans: c9B,
        bans: c9B
      });
    }
    return out;
  }

  function buildSeriesRoadmap(totalMatches, previousGames, currentGameNum, c9Pools, oppPools, isSoft, liveSuggestion, currentOppPicks, currentInGameUsed) {
    const roadmap = [];
    const burnedC9 = new Set();
    const burnedOpp = new Set();
    const { c9Lookup, oppLookup } = buildComfortAndThreatLookups(c9Pools, oppPools);

    const stageThemes = [
      "Steal Shared High-WR Flexes & Probe Shallowest Role",
      "Pinch Depleted Comfort Pool & Deploy Dive Core",
      "Series Decider: Full Role Starvation & Pocket Counters",
      "Deep Fearless Squeeze: Punish Off-Comfort Fallbacks",
      "Game 5 Ultimate Lockout: Reserve High-WR Scaling Core"
    ];

    for (let idx = 0; idx < Math.min(previousGames.length, totalMatches); idx++) {
      const g = previousGames[idx];
      const mNum = idx + 1;
      const lockedBeforeCompleted = burnedC9.size;
      const c9P = (g.c9_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      const oppP = (g.opp_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      const rawC9Bans = (g.c9_bans || []).filter(cid => CHAMP_BY_ID[cid]);
      const rawAllBans = (g.bans || []).filter(cid => CHAMP_BY_ID[cid]);

      const compBanIds = [];
      const pickedInMatch = new Set(c9P.concat(oppP));
      rawC9Bans.concat(rawAllBans).forEach(cid => {
        if (compBanIds.length < 5 && !compBanIds.includes(cid) && !pickedInMatch.has(cid)) {
          compBanIds.push(cid);
        }
      });
      if (compBanIds.length < 5) {
        const threatFallback = Object.keys(oppLookup)
          .filter(cid => !pickedInMatch.has(cid) && !burnedOpp.has(cid))
          .sort((a, b) => oppLookup[b].wr_pct - oppLookup[a].wr_pct);
        threatFallback.forEach(cid => {
          if (compBanIds.length < 5 && !compBanIds.includes(cid)) compBanIds.push(cid);
        });
      }
      if (compBanIds.length < 5) {
        for (const c of SORTED_META_CHAMPS) {
          if (!pickedInMatch.has(c.id) && !compBanIds.includes(c.id)) compBanIds.push(c.id);
          if (compBanIds.length === 5) break;
        }
      }

      if (isSoft) {
        c9P.forEach(c => burnedC9.add(c));
        oppP.forEach(c => burnedOpp.add(c));
      } else {
        c9P.concat(oppP).forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
      }

      const compRoles = assignPicksToRoles(c9P.slice(0, 5), c9Pools);
      const remPhrase = remainingMatchesPhrase(mNum, totalMatches);
      roadmap.push({
        match_number: mNum,
        status: "COMPLETED",
        synthesized: Boolean(g.synthesized),
        locked_before: lockedBeforeCompleted,
        projected_wr: 55,
        headline: g.synthesized
          ? `Match ${mNum} Projected Prior — ${isSoft ? "5/Team" : "10"} Champions Locked`
          : `Match ${mNum} Completed — ${isSoft ? "5/Team" : "10"} Champions Locked`,
        deny_goal: remPhrase
          ? `Locked out picks from returning in ${remPhrase}.`
          : "Series decider completed.",
        bans: compBanIds.slice(0, 5).map(cid => ({
          id: cid,
          name: CHAMP_BY_ID[cid].name,
          role: oppLookup[cid] ? oppLookup[cid].role : CHAMP_BY_ID[cid].roles[0],
          icon: CHAMP_BY_ID[cid].icon,
          wr_pct: oppLookup[cid] ? oppLookup[cid].wr_pct : pyRound((CHAMP_BY_ID[cid].global_wr || 0.52) * 100)
        })),
        picks: ROLES.filter(r => compRoles[r]).map(r => {
          const cid = compRoles[r];
          return {
            id: cid,
            name: CHAMP_BY_ID[cid].name,
            role: r,
            player: c9Pools[r].player,
            icon: CHAMP_BY_ID[cid].icon,
            wr_pct: c9Lookup[cid] ? pyRound(c9Lookup[cid].wr * 100) : pyRound((CHAMP_BY_ID[cid].global_wr || 0.54) * 100)
          };
        })
      });
    }

    for (let mNum = roadmap.length + 1; mNum <= totalMatches; mNum++) {
      const lockedBefore = burnedC9.size;
      if (mNum === currentGameNum && liveSuggestion) {
        const matchPicks = (liveSuggestion.lineup || []).filter(s => CHAMP_BY_ID[s.id]).map(s => ({
          id: s.id, name: s.name, role: s.role, player: s.player, icon: s.icon, wr_pct: s.wr_pct, locked: Boolean(s.locked)
        }));
        const matchPickIds = new Set(matchPicks.map(p => p.id));
        const matchBans = (liveSuggestion.bans || []).slice(0, 5).filter(b => CHAMP_BY_ID[b.id]).map(b => ({
          id: b.id, name: b.name, role: b.role, icon: b.icon, wr_pct: b.wr_pct, locked: Boolean(b.locked)
        }));
        const matchBanIds = new Set(matchBans.map(b => b.id));
        const simOppIds = new Set((currentOppPicks || []).filter(cid => CHAMP_BY_ID[cid]));
        const oppFilledNow = new Set(Object.keys(assignPicksToRoles(Array.from(simOppIds), oppPools)));
        const blockedNow = new Set([...Array.from(currentInGameUsed || []), ...matchPickIds, ...matchBanIds]);

        ROLES.forEach(r => {
          if (oppFilledNow.has(r)) return;
          let pickedForR = false;
          for (const p of oppPools[r].picks) {
            if (CHAMP_BY_ID[p.id] && !burnedOpp.has(p.id) && !blockedNow.has(p.id) && !simOppIds.has(p.id)) {
              simOppIds.add(p.id);
              pickedForR = true;
              break;
            }
          }
          if (!pickedForR) {
            for (const c of SORTED_META_CHAMPS) {
              if (c.roles.includes(r) && !burnedOpp.has(c.id) && !blockedNow.has(c.id) && !simOppIds.has(c.id)) {
                simOppIds.add(c.id);
                break;
              }
            }
          }
        });

        if (isSoft) {
          matchPickIds.forEach(c => burnedC9.add(c));
          simOppIds.forEach(c => burnedOpp.add(c));
        } else {
          matchPickIds.forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
          simOppIds.forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
        }

        const lockedCnt = matchPicks.filter(p => p.locked).length;
        const remPhrase = remainingMatchesPhrase(mNum, totalMatches);
        roadmap.push({
          match_number: mNum,
          status: "CURRENT",
          synced_live: true,
          locked_before: lockedBefore,
          projected_wr: liveSuggestion.full_line_wr || 56,
          headline: `Match ${mNum}: Live Synced AI Suggestion`,
          deny_goal: remPhrase
            ? `Synced with current match board (${lockedCnt}/5 C9 picks locked; carries locks into ${remPhrase}).`
            : `Synced with current decider board (${lockedCnt}/5 C9 picks locked).`,
          bans: matchBans,
          all_bans: matchBans,
          picks: matchPicks
        });
        continue;
      }

      const alloc = planUpcomingMatchAlloc(mNum, burnedC9, burnedOpp, c9Pools, oppPools);
      if (isSoft) {
        alloc.matchPickIds.forEach(c => burnedC9.add(c));
        alloc.simOppIds.forEach(c => burnedOpp.add(c));
      } else {
        alloc.matchPickIds.forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
        alloc.simOppIds.forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
      }

      const avgWr = alloc.matchPicks.reduce((s, x) => s + x.wr_pct, 0) / Math.max(1, alloc.matchPicks.length);
      const projWr = Math.min(74, Math.max(53, pyRound(avgWr * 0.55 + 24 + Math.min(8, (mNum - 1) * 2))));
      const remAfter = oppPools[alloc.chokeRole].picks.filter(
        p => (p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id) && !alloc.matchBanIds.has(p.id)
      ).length;

      roadmap.push({
        match_number: mNum,
        status: mNum === currentGameNum ? "CURRENT" : "UPCOMING",
        locked_before: lockedBefore,
        projected_wr: projWr,
        headline: `Match ${mNum}: ${stageThemes[Math.min(mNum - 1, stageThemes.length - 1)]}`,
        deny_goal: `Target ${alloc.chokePlayer} (${alloc.chokeRole}) — leaves ${remAfter} S/A comfort picks (${pyRound(oppPools[alloc.chokeRole].drop_off_wr * 100)}% fallback WR).`,
        bans: alloc.matchBans,
        all_bans: alloc.matchBans,
        picks: alloc.matchPicks
      });
    }
    return roadmap;
  }

  function parseOptionalGameNumber(rawGn, totalMatches) {
    if (rawGn === undefined || rawGn === null || typeof rawGn === "boolean") return null;
    if (typeof rawGn === "number") {
      if (!Number.isFinite(rawGn)) return null;
      return Math.max(1, Math.min(totalMatches, Math.trunc(rawGn)));
    }
    if (typeof rawGn === "string") {
      const s = rawGn.trim();
      if (!s) return null;
      const n = Number(s);
      if (!Number.isFinite(n)) return null;
      return Math.max(1, Math.min(totalMatches, Math.trunc(n)));
    }
    return null;
  }

  function analyzeDraft(body) {
    const safeBody = (body && typeof body === "object") ? body : {};
    const profile = OPPONENT_PROFILES[safeBody.opponent_id] || OPPONENT_PROFILES.tl_lta;
    const oppPools = profile.player_pools;
    const oppName = profile.raw_name || profile.name;
    const c9Pools = buildC9Pools();

    const totalMatches = String(safeBody.series_format || "BO5").toUpperCase() === "BO3" ? 3 : 5;
    const isSoft = String(safeBody.fearless_mode || "HARD").toUpperCase() === "SOFT";
    const c9SideUp = String(safeBody.c9_side || "BLUE").toUpperCase() === "RED" ? "RED" : "BLUE";
    const oppSideUp = c9SideUp === "RED" ? "BLUE" : "RED";

    const cleanPrev = sanitizePreviousGames(safeBody.previous_games).slice(0, totalMatches - 1);
    let trimmedPrev = cleanPrev;
    const reqGameNum = parseOptionalGameNumber(safeBody.game_number, totalMatches);
    if (reqGameNum !== null) {
      const targetPrevLen = reqGameNum - 1;
      if (cleanPrev.length > targetPrevLen) {
        trimmedPrev = cleanPrev.slice(0, targetPrevLen);
      } else if (cleanPrev.length < targetPrevLen) {
        trimmedPrev = synthesizePriorGames(cleanPrev, targetPrevLen, c9Pools, oppPools, isSoft);
      }
    }

    const mutualMap = computeFearlessLockedMap(trimmedPrev, "BOTH");
    const c9OnlyMap = computeFearlessLockedMap(trimmedPrev, "C9");
    const oppOnlyMap = computeFearlessLockedMap(trimmedPrev, "OPP");

    const c9FearlessSet = new Set(Object.keys(isSoft ? c9OnlyMap : mutualMap));
    const oppFearlessSet = new Set(Object.keys(isSoft ? oppOnlyMap : mutualMap));

    const blueBans = [], redBans = [], bluePicks = [], redPicks = [];
    const validDraftActions = [];
    const seenInDraft = new Set();
    let validIdx = 0;
    const rawActions = Array.isArray(safeBody.draft_actions) ? safeBody.draft_actions : [];
    for (let i = 0; i < rawActions.length; i++) {
      const act = rawActions[i];
      if (validIdx >= 20 || !act || typeof act !== "object") continue;
      const cid = String(act.champ_id || "");
      if (!cid || !CHAMP_BY_ID[cid] || seenInDraft.has(cid)) continue;
      const [side, kind] = PRO_DRAFT_SEQUENCE[validIdx];
      const actSide = act.side ? String(act.side).toUpperCase() : "";
      const actKind = act.action ? String(act.action).toUpperCase() : "";
      if ((actSide && actSide !== side) || (actKind && actKind !== kind)) break;
      const actorIsC9 = side === c9SideUp;
      const lockedForTurn = kind === "PICK"
        ? (actorIsC9 ? c9FearlessSet : oppFearlessSet)
        : (actorIsC9 ? oppFearlessSet : c9FearlessSet);
      if (lockedForTurn.has(cid)) continue;
      seenInDraft.add(cid);
      validIdx += 1;
      validDraftActions.push({ side, action: kind, champ_id: cid });
      if (kind === "BAN") (side === "BLUE" ? blueBans : redBans).push(cid);
      else (side === "BLUE" ? bluePicks : redPicks).push(cid);
    }

    const turnIndex = validIdx;
    const c9PicksList = c9SideUp === "BLUE" ? bluePicks : redPicks;
    const oppPicksList = c9SideUp === "BLUE" ? redPicks : bluePicks;
    const allBans = blueBans.concat(redBans);

    const inGameUsed = new Set([].concat(allBans, c9PicksList, oppPicksList));
    const c9Unavailable = new Set([...c9FearlessSet, ...inGameUsed]);
    const oppUnavailable = new Set([...oppFearlessSet, ...inGameUsed]);

    const c9RoleAssign = assignPicksToRoles(c9PicksList, c9Pools);
    const oppRoleAssign = assignPicksToRoles(oppPicksList, oppPools);
    const c9Filled = new Set(Object.keys(c9RoleAssign));
    const oppFilled = new Set(Object.keys(oppRoleAssign));

    let turnInfo;
    if (turnIndex < 20) {
      const [tSide, tAction, tPhase] = PRO_DRAFT_SEQUENCE[turnIndex];
      const tActor = tSide === c9SideUp ? "C9" : "OPPONENT";
      turnInfo = {
        index: turnIndex, step_number: turnIndex + 1, total_steps: 20, complete: false,
        side: tSide, action: tAction, phase: tPhase, actor: tActor,
        team_name: tActor === "C9" ? "Cloud9 Kia" : oppName
      };
    } else {
      turnInfo = {
        index: 20, step_number: 20, total_steps: 20, complete: true,
        side: "DONE", action: "DONE", phase: "Draft Complete", actor: "NONE", team_name: "Stage Ready"
      };
    }

    let activeLockedMap = mutualMap;
    let unavailable = c9Unavailable;
    if (turnInfo.action === "PICK") {
      activeLockedMap = (isSoft && turnInfo.actor === "C9") ? c9OnlyMap : (isSoft ? oppOnlyMap : mutualMap);
      unavailable = turnInfo.actor === "C9" ? c9Unavailable : oppUnavailable;
    } else if (turnInfo.action === "BAN") {
      activeLockedMap = (isSoft && turnInfo.actor === "C9") ? oppOnlyMap : (isSoft ? c9OnlyMap : mutualMap);
      unavailable = turnInfo.actor === "C9" ? oppUnavailable : c9Unavailable;
    } else if (isSoft) {
      activeLockedMap = c9OnlyMap;
    }
    const fearlessLockedIds = Object.keys(activeLockedMap).sort();

    const { c9Lookup: c9ComfortLookup, oppLookup: oppThreatLookup } = buildComfortAndThreatLookups(c9Pools, oppPools);

    const pinchAlerts = [];
    const banCandidates = [];
    ROLES.forEach(role => {
      if (oppFilled.has(role)) return;
      const rInfo = oppPools[role];
      const rem = rInfo.picks.filter(p => !oppUnavailable.has(p.id) && CHAMP_BY_ID[p.id]);
      const saRem = rem.filter(p => p.tier === "S" || p.tier === "A");

      if (saRem.length === 0) {
        pinchAlerts.push({
          severity: "LOCKED_OUT",
          role,
          player: rInfo.player,
          bullet: `${rInfo.player} (${role}) forced onto ${pyRound(rInfo.drop_off_wr * 100)}% WR off-comfort pool!`
        });
      } else if (saRem.length === 1) {
        const lastPick = saRem[0];
        pinchAlerts.push({
          severity: "CRITICAL_PINCH",
          role,
          player: rInfo.player,
          target_champ: lastPick.id,
          bullet: `Deny ${CHAMP_BY_ID[lastPick.id].name} — ${rInfo.player} (${role}) drops to ${pyRound(rInfo.drop_off_wr * 100)}% WR!`
        });
      }

      rem.forEach(p => {
        const ch = CHAMP_BY_ID[p.id];
        const gWr = ch.global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        const wrPct = pyRound(est * 100);
        const dropPct = pyRound(rInfo.drop_off_wr * 100);
        const wrSwing = Math.max(3, pyRound((est - rInfo.drop_off_wr) * 32));
        const isLastPinch = saRem.length === 1 && (p.tier === "S" || p.tier === "A");
        const isDoublePinch = saRem.length === 2 && (p.tier === "S" || p.tier === "A");
        const score = est * 70 + Math.min(p.games, 12) * 2.2 + (isLastPinch ? 24 : (isDoublePinch ? 10 : 0));
        const b1 = `${rInfo.player}: ${wrPct}% Win Rate (${p.games}G)`;
        const b2 = isLastPinch ? `Chokes ${role} to ${dropPct}% WR (+${wrSwing}% C9 edge)` : `Blocks +${wrSwing}% opponent win spike`;
        banCandidates.push({
          id: p.id, name: ch.name, role, player: rInfo.player, wr_pct: wrPct, wr_swing: wrSwing,
          icon: ch.icon, splash: ch.splash, badge: isLastPinch ? `${wrPct}% WR • PINCH` : `${wrPct}% OPP WR`,
          score: Number(score.toFixed(1)), bullets: [b1, b2],
          bullet: `Ban ${ch.name} (${role}) — ${b1}; ${b2}.`
        });
      });
    });
    if (banCandidates.length < 12) {
      for (const c of SORTED_META_CHAMPS) {
        if (!oppUnavailable.has(c.id) && !banCandidates.some(b => b.id === c.id)) {
          const gPct = pyRound((c.global_wr || 0.52) * 100);
          banCandidates.push({
            id: c.id, name: c.name, role: c.roles[0], player: oppName, wr_pct: gPct, wr_swing: 4,
            icon: c.icon, splash: c.splash, badge: `${gPct}% META WR`,
            score: gPct, bullets: [`${gPct}% Pro Meta Win Rate`, "Blocks late counter-pick"],
            bullet: `Ban ${c.name} (${gPct}% Meta WR).`
          });
        }
        if (banCandidates.length >= 12) break;
      }
    }
    banCandidates.sort((a, b) => b.score - a.score);

    const pickCandidates = [];
    const c9HasAp = c9PicksList.some(c => (CHAMP_BY_ID[c]?.tags || []).includes("ap"));
    const c9HasFrontline = c9PicksList.some(c => (CHAMP_BY_ID[c]?.tags || []).includes("frontline"));

    function buildRoleFallbackPool(role, basePicks) {
      const pool = basePicks.slice();
      const known = new Set(pool.map(p => p.id));
      const extras = CHAMPIONS
        .filter(c => c.roles.includes(role) && !known.has(c.id))
        .sort((a, b) => {
          const aOff = a.roles[0] !== role ? 1 : 0;
          const bOff = b.roles[0] !== role ? 1 : 0;
          if (aOff !== bOff) return aOff - bOff;
          if (b.global_wr !== a.global_wr) return b.global_wr - a.global_wr;
          return a.id.localeCompare(b.id);
        });
      extras.forEach(c => pool.push({ id: c.id, games: 2, wr: c.global_wr || 0.51, tier: "B" }));
      return pool;
    }

    ROLES.forEach(role => {
      if (c9Filled.has(role)) return;
      const c9Role = c9Pools[role];
      const pool = buildRoleFallbackPool(role, c9Role.picks);
      const oppRoleSa = {};
      oppPools[role].picks.forEach(op => { if (op.tier === "S" || op.tier === "A") oppRoleSa[op.id] = op; });

      const availPool = pool.filter(p => !c9Unavailable.has(p.id) && CHAMP_BY_ID[p.id]);
      availPool.slice(0, 16).forEach((p, rankIdx) => {
        const ch = CHAMP_BY_ID[p.id];
        const gWr = ch.global_wr || 0.51;
        const est = shrunkWr(p.wr, p.games, gWr);
        const wrPct = pyRound(est * 100);
        let score = est * 76 + Math.min(p.games, 10) * 1.8 - rankIdx * 1.6;
        const b1 = `${c9Role.player}: ${wrPct}% Win Rate (${p.games}G)`;
        let b2 = `Highest-WR available ${role} comfort`;
        const isSteal = Boolean(oppRoleSa[p.id]) && !oppFilled.has(role);
        let badge = `${wrPct}% WR`;
        const ctrs = oppPicksList.filter(e => (ch.counters || []).includes(e)).map(e => CHAMP_BY_ID[e].name);
        const syns = c9PicksList.filter(a => (ch.synergy || []).includes(a)).map(a => CHAMP_BY_ID[a].name);

        if (isSteal) {
          const oppWr = pyRound(shrunkWr(oppRoleSa[p.id].wr, oppRoleSa[p.id].games, gWr) * 100);
          score += 14.5;
          b2 = `Steals ${oppPools[role].player}'s ${oppWr}% WR pick`;
          badge = `${wrPct}% WR • STEAL`;
        } else if (ctrs.length) {
          score += 14;
          b2 = `Direct counter vs ${ctrs[0]}`;
          badge = `${wrPct}% WR • COUNTER`;
        } else if (syns.length) {
          score += 11;
          b2 = `High-WR combo with ${syns[0]}`;
          badge = `${wrPct}% WR • COMBO`;
        } else if (!c9HasFrontline && (ch.tags || []).includes("frontline") && c9PicksList.length >= 2) {
          score += 9.5;
          b2 = "Completes frontline engage";
          badge = `${wrPct}% WR • TANK`;
        } else if (!c9HasAp && (ch.tags || []).includes("ap") && c9PicksList.length >= 2) {
          score += 9.5;
          b2 = "Balances magic damage threat";
          badge = `${wrPct}% WR • AP`;
        }

        pickCandidates.push({
          id: p.id, name: ch.name, role, player: c9Role.player, wr_pct: wrPct, is_steal: isSteal,
          icon: ch.icon, splash: ch.splash, badge, score: Number(score.toFixed(1)), bullets: [b1, b2],
          bullet: `Pick ${ch.name} (${wrPct}% WR) — ${b1}; ${b2}.`
        });
      });
    });
    pickCandidates.sort((a, b) => b.score - a.score);

    const topPicks = [];
    const seenRoles = new Set();
    pickCandidates.forEach(c => {
      if (topPicks.length < 4 && !seenRoles.has(c.role)) {
        topPicks.push(c);
        seenRoles.add(c.role);
      }
    });
    if (topPicks.length < 4) {
      pickCandidates.forEach(c => {
        if (topPicks.length < 4 && !topPicks.some(x => x.id === c.id)) {
          topPicks.push(c);
        }
      });
    }

    // Opponent Denial Playbook (Recipes 1, 2, and 3 matching Python 1-for-1)
    const denialPlaybook = [];
    const unfilledOppRoles = ROLES.filter(r => !oppFilled.has(r));
    if (unfilledOppRoles.length) {
      const rankings = unfilledOppRoles.map(r => {
        const remSa = oppPools[r].picks.filter(p => (p.tier === "S" || p.tier === "A") && !oppUnavailable.has(p.id) && CHAMP_BY_ID[p.id]);
        return { cnt: remSa.length, drop: oppPools[r].drop_off_wr, role: r, remSa };
      }).sort((a, b) => (a.cnt - b.cnt) || (a.drop - b.drop));
      const top = rankings[0];
      const targets = top.remSa.slice(0, 2).map(p => ({
        id: p.id, name: CHAMP_BY_ID[p.id].name, icon: CHAMP_BY_ID[p.id].icon,
        how: (c9ComfortLookup[p.id] && !c9Filled.has(top.role)) ? "STEAL" : "BAN"
      }));
      denialPlaybook.push({
        tag: targets.length ? `1. CHOKE ${top.role} POOL` : `1. ${top.role} LOCKED OUT`,
        title: targets.length ? `Starve ${oppPools[top.role].player} (${top.role})` : `${oppPools[top.role].player} Already Starved!`,
        targets,
        summary: targets.length
          ? `${targets.map(t => `${t.how} ${t.name}`).join(" + ")} — ${oppPools[top.role].player} drops to ${pyRound(top.drop * 100)}% WR off-comfort fallback.`
          : `${oppPools[top.role].player} has 0 S/A picks left (${pyRound(top.drop * 100)}% WR) — focus bans on other lanes.`
      });
    }

    const stealPick = pickCandidates.find(p => p.is_steal);
    if (stealPick) {
      denialPlaybook.push({
        tag: "2. STEAL & DENY",
        title: `First-Pick ${stealPick.name} (Save a Ban!)`,
        targets: [{ id: stealPick.id, name: stealPick.name, icon: stealPick.icon, how: "PICK" }],
        summary: `Gives ${stealPick.player} ${stealPick.wr_pct}% WR AND blocks ${oppName} for the rest of the series.`
      });
    } else if (banCandidates[0]) {
      const bc = banCandidates[0];
      denialPlaybook.push({
        tag: "2. CUT #1 WIN SPIKE",
        title: `Hard-Ban ${bc.name} (${bc.wr_pct}% WR)`,
        targets: [{ id: bc.id, name: bc.name, icon: bc.icon, how: "BAN" }],
        summary: `Removes ${bc.player}'s highest win-rate carry (+${bc.wr_swing}% C9 win swing).`
      });
    }

    const counterCards = pickCandidates.filter(p => p.badge.includes("COUNTER"));
    if (oppPicksList.length && counterCards.length) {
      const cc = counterCards[0];
      denialPlaybook.push({
        tag: "3. PUNISH LOCKED PICK",
        title: `Counter with ${cc.name} (${cc.wr_pct}% WR)`,
        targets: [{ id: cc.id, name: cc.name, icon: cc.icon, how: "PICK" }],
        summary: `${cc.bullets[1]} and shuts down ${oppName}'s engage window.`
      });
    } else if (banCandidates.length) {
      const alreadyFeatured = new Set(denialPlaybook.flatMap(dp => (dp.targets || []).map(t => t.id)));
      let jglSupBans = banCandidates.filter(b => (b.role === "JGL" || b.role === "SUP") && !alreadyFeatured.has(b.id));
      if (!jglSupBans.length) {
        jglSupBans = banCandidates.filter(b => b.role === "JGL" || b.role === "SUP");
      }
      const jb = jglSupBans[0] || banCandidates[Math.min(1, banCandidates.length - 1)];
      denialPlaybook.push({
        tag: "3. BREAK ENGAGE ENGINE",
        title: `Cut ${jb.name} (${jb.role} Setup)`,
        targets: [{ id: jb.id, name: jb.name, icon: jb.icon, how: "BAN" }],
        summary: `Stops ${jb.player} (${jb.wr_pct}% WR) from enabling ${oppName}'s mid/bot carries.`
      });
    }

    // Live Projected Win Rate Meter (with pinch & counter bonuses matching Python)
    let projWr = c9SideUp === "BLUE" ? 52.0 : 50.5;
    c9PicksList.forEach(cid => {
      if (c9ComfortLookup[cid]) {
        projWr += (c9ComfortLookup[cid].wr - 0.50) * 26.0;
      } else {
        projWr += ((CHAMP_BY_ID[cid]?.global_wr || 0.51) - 0.50) * 20.0;
      }
    });
    oppPicksList.forEach(cid => {
      let oppWr = 0.50;
      ROLES.forEach(r => oppPools[r].picks.forEach(p => {
        if (p.id === cid) oppWr = shrunkWr(p.wr, p.games, CHAMP_BY_ID[cid]?.global_wr || 0.51);
      }));
      projWr -= (oppWr - 0.50) * 22.0;
    });
    unfilledOppRoles.forEach(r => {
      const remSaN = oppPools[r].picks.filter(p => (p.tier === "S" || p.tier === "A") && !oppUnavailable.has(p.id)).length;
      if (remSaN === 0) projWr += 3.2;
      else if (remSaN === 1) projWr += 1.4;
    });
    c9PicksList.forEach(c9Cid => {
      const ctrs = CHAMP_BY_ID[c9Cid]?.counters || [];
      oppPicksList.forEach(opCid => {
        if (ctrs.includes(opCid)) projWr += 2.8;
      });
    });
    const projectedC9Wr = Math.min(78, Math.max(34, pyRound(projWr)));
    const wrDeltaNum = projectedC9Wr - 50;

    let opponentAiMove = null;
    if (!turnInfo.complete && turnInfo.actor === "OPPONENT") {
      if (turnInfo.action === "BAN") {
        const pool = [];
        ROLES.forEach(r => {
          if (c9Filled.has(r)) return;
          c9Pools[r].picks.slice(0, 5).forEach((p, idx) => {
            if (c9Unavailable.has(p.id) || !CHAMP_BY_ID[p.id]) return;
            const est = shrunkWr(p.wr, p.games, CHAMP_BY_ID[p.id].global_wr || 0.51);
            pool.push({ sc: est * 55 + Math.min(p.games, 10) * 2.4 - idx * 2, id: p.id, role: r, why: `Respect-ban vs ${c9Pools[r].player}` });
          });
        });
        pool.sort((a, b) => b.sc - a.sc);
        const chId = pool[0] ? pool[0].id : CHAMPIONS.find(c => !unavailable.has(c.id)).id;
        opponentAiMove = { side: oppSideUp, action: "BAN", champ_id: chId, name: CHAMP_BY_ID[chId].name, role: pool[0]?.role || CHAMP_BY_ID[chId].roles[0], reason: pool[0]?.why || "Meta ban" };
      } else {
        const pool = [];
        ROLES.forEach(r => {
          if (oppFilled.has(r)) return;
          const rem = oppPools[r].picks.filter(p => !oppUnavailable.has(p.id) && CHAMP_BY_ID[p.id]);
          const saRem = rem.filter(p => p.tier === "S" || p.tier === "A");
          rem.slice(0, 6).forEach((p, idx) => {
            const est = shrunkWr(p.wr, p.games, CHAMP_BY_ID[p.id].global_wr || 0.51);
            pool.push({ sc: est * 52 + Math.min(p.games, 10) * 2.4 + (saRem.length === 1 ? 14 : 0) - idx * 2.5, id: p.id, role: r, why: `${oppPools[r].player} comfort pick` });
          });
          if (!rem.length) {
            const fb = CHAMPIONS.find(c => c.roles.includes(r) && !oppUnavailable.has(c.id));
            if (fb) pool.push({ sc: 25, id: fb.id, role: r, why: `${oppPools[r].player} fallback ${r}` });
          }
        });
        pool.sort((a, b) => b.sc - a.sc);
        const chId = pool[0] ? pool[0].id : CHAMPIONS.find(c => !unavailable.has(c.id)).id;
        opponentAiMove = { side: oppSideUp, action: "PICK", champ_id: chId, name: CHAMP_BY_ID[chId].name, role: pool[0]?.role || CHAMP_BY_ID[chId].roles[0], reason: pool[0]?.why || "Flex pick" };
      }
    }

    const c9Slots = [], oppSlots = [];
    ROLES.forEach(role => {
      const c9Cid = c9RoleAssign[role] || null;
      const c9Ch = c9Cid ? CHAMP_BY_ID[c9Cid] : null;
      c9Slots.push({
        role, player: c9Pools[role].player, picked: Boolean(c9Ch), champ_id: c9Cid,
        champ_name: c9Ch ? c9Ch.name : null,
        wr_pct: c9Cid ? pyRound((c9ComfortLookup[c9Cid]?.wr || c9Ch.global_wr || 0.52) * 100) : null,
        icon: c9Ch ? c9Ch.icon : null, splash: c9Ch ? c9Ch.splash : null
      });
      const oppCid = oppRoleAssign[role] || null;
      const oppCh = oppCid ? CHAMP_BY_ID[oppCid] : null;
      const oppRemSa = oppPools[role].picks.filter(p => (p.tier === "S" || p.tier === "A") && !oppUnavailable.has(p.id) && CHAMP_BY_ID[p.id]);
      oppSlots.push({
        role, player: oppPools[role].player, picked: Boolean(oppCh), champ_id: oppCid,
        champ_name: oppCh ? oppCh.name : null, icon: oppCh ? oppCh.icon : null, splash: oppCh ? oppCh.splash : null,
        remaining_sa: oppRemSa.length,
        pool_state: oppCh ? "LOCKED" : (oppRemSa.length <= 1 ? "PINCHED" : (oppRemSa.length === 2 ? "THIN" : "DEEP")),
        top_threats: oppRemSa.slice(0, 2).map(p => ({ id: p.id, name: CHAMP_BY_ID[p.id].name, icon: CHAMP_BY_ID[p.id].icon }))
      });
    });

    // Dynamic AI Whole-Line Joint Multi-Role Solver (matching Python 1-for-1)
    const c9OwnBans = c9SideUp === "BLUE" ? blueBans : redBans;
    const chosenLineupIds = new Set(c9PicksList);
    const wholeByRole = {};
    let lineHasAp = Array.from(chosenLineupIds).some(c => (CHAMP_BY_ID[c]?.tags || []).includes("ap"));
    let lineHasFrontline = Array.from(chosenLineupIds).some(c => (CHAMP_BY_ID[c]?.tags || []).includes("frontline"));

    ROLES.forEach(role => {
      if (c9RoleAssign[role]) {
        const cid = c9RoleAssign[role];
        const ch = CHAMP_BY_ID[cid];
        wholeByRole[role] = {
          role, player: c9Pools[role].player, id: cid, name: ch.name, icon: ch.icon,
          wr_pct: pyRound((c9ComfortLookup[cid]?.wr || ch.global_wr || 0.52) * 100),
          locked: true, tag: "LOCKED", reason: "Locked in current match", score: 999
        };
      }
    });

    const unfilledC9Roles = ROLES.filter(r => !wholeByRole[r]);
    unfilledC9Roles.forEach((role, idxR) => {
      const c9R = c9Pools[role];
      const rolePool = buildRoleFallbackPool(role, c9R.picks);
      const oppRoleSaSet = new Set(
        oppPools[role].picks.filter(op => op.tier === "S" || op.tier === "A").map(op => op.id)
      );
      const rolesLeftAfter = unfilledC9Roles.length - idxR - 1;
      const availLinePool = rolePool.filter(p => !c9Unavailable.has(p.id) && !chosenLineupIds.has(p.id) && CHAMP_BY_ID[p.id]);

      let bestSlot = null;
      availLinePool.slice(0, 16).forEach((p, rankIdx) => {
        const cid = p.id;
        const ch = CHAMP_BY_ID[cid];
        const gWr = ch.global_wr || 0.51;
        const estWr = shrunkWr(p.wr, p.games, gWr);
        const wrPct = pyRound(estWr * 100);
        let sc = estWr * 78 + Math.min(p.games, 10) * 1.8 - rankIdx * 1.4;
        let tag = `${wrPct}% WR`;
        let why = `${c9R.player} comfort (${wrPct}% WR)`;

        const ctrs = oppPicksList.filter(e => (ch.counters || []).includes(e) && CHAMP_BY_ID[e]).map(e => CHAMP_BY_ID[e].name);
        const syns = Array.from(chosenLineupIds).filter(a => (ch.synergy || []).includes(a) && CHAMP_BY_ID[a]).map(a => CHAMP_BY_ID[a].name);

        if (oppRoleSaSet.has(cid) && !oppFilled.has(role)) {
          sc += 14.5;
          tag = `STEAL • ${wrPct}%`;
          why = `Steals ${oppPools[role].player}'s comfort`;
        } else if (ctrs.length) {
          sc += 14.0;
          tag = `COUNTER • ${wrPct}%`;
          why = `Counters ${ctrs[0]}`;
        } else if (syns.length) {
          sc += 11.5;
          tag = `SYNERGY • ${wrPct}%`;
          why = `Combos with ${syns[0]}`;
        }

        if (!lineHasFrontline && (ch.tags || []).includes("frontline")) {
          sc += rolesLeftAfter <= 1 ? 13.0 : 7.5;
          if (!tag.includes("STEAL") && !tag.includes("COUNTER")) {
            tag = `TANK • ${wrPct}%`;
            why = "Completes frontline engage";
          }
        }
        if (!lineHasAp && (ch.tags || []).includes("ap")) {
          sc += rolesLeftAfter <= 1 ? 13.0 : 7.5;
          if (!tag.includes("STEAL") && !tag.includes("COUNTER")) {
            tag = `AP • ${wrPct}%`;
            why = "Adds needed magic damage";
          }
        }

        const candObj = {
          role, player: c9R.player, id: cid, name: ch.name, icon: ch.icon,
          wr_pct: wrPct, locked: false, tag, reason: why, score: Number(sc.toFixed(1))
        };
        if (!bestSlot || candObj.score > bestSlot.score) {
          bestSlot = candObj;
        }
      });

      if (bestSlot) {
        chosenLineupIds.add(bestSlot.id);
        const chTags = CHAMP_BY_ID[bestSlot.id].tags || [];
        if (chTags.includes("ap")) lineHasAp = true;
        if (chTags.includes("frontline")) lineHasFrontline = true;
        wholeByRole[role] = bestSlot;
      }
    });

    const orderedLineup = ROLES.map(r => wholeByRole[r]).filter(Boolean);

    const wholeBanLine = [];
    const usedBans = new Set();
    c9OwnBans.slice(0, 5).forEach(cid => {
      if (CHAMP_BY_ID[cid]) {
        const bCh = CHAMP_BY_ID[cid];
        const threat = oppThreatLookup[cid];
        const lockedWr = threat ? threat.wr_pct : pyRound((bCh.global_wr || 0.52) * 100);
        const lockedRole = threat ? threat.role : bCh.roles[0];
        const lockedReason = threat ? `Banned (${threat.player} ${lockedWr}% WR)` : "Banned";
        wholeBanLine.push({
          id: cid, name: bCh.name, role: lockedRole, icon: bCh.icon,
          wr_pct: lockedWr, locked: true, reason: lockedReason
        });
        usedBans.add(cid);
      }
    });
    banCandidates.forEach(bc => {
      if (wholeBanLine.length < 5 && !chosenLineupIds.has(bc.id) && !usedBans.has(bc.id) && !oppUnavailable.has(bc.id)) {
        wholeBanLine.push({ id: bc.id, name: bc.name, role: bc.role, icon: bc.icon, wr_pct: bc.wr_pct, locked: false, reason: bc.bullets[0] });
        usedBans.add(bc.id);
      }
    });
    if (wholeBanLine.length < 5) {
      for (const c of SORTED_META_CHAMPS) {
        if (wholeBanLine.length >= 5) break;
        if (!oppUnavailable.has(c.id) && !chosenLineupIds.has(c.id) && !usedBans.has(c.id)) {
          const gPct = pyRound((c.global_wr || 0.52) * 100);
          wholeBanLine.push({ id: c.id, name: c.name, role: c.roles[0], icon: c.icon, wr_pct: gPct, locked: false, reason: "High-WR flex deny" });
          usedBans.add(c.id);
        }
      }
    }

    let nextMove = null;
    if (!turnInfo.complete && turnInfo.actor === "C9") {
      if (turnInfo.action === "BAN") {
        const nb = wholeBanLine.find(b => !b.locked);
        if (nb) {
          nb.is_next_turn = true;
          nextMove = { action: "BAN", id: nb.id, name: nb.name, role: nb.role, icon: nb.icon, label: `Ban ${nb.name} (${nb.wr_pct}% Opp WR)` };
        }
      } else {
        const np = orderedLineup.filter(s => !s.locked).sort((a, b) => b.score - a.score)[0];
        if (np) {
          np.is_next_turn = true;
          nextMove = { action: "PICK", id: np.id, name: np.name, role: np.role, player: np.player, icon: np.icon, label: `Pick ${np.name} for ${np.player} (${np.role} • ${np.wr_pct}% WR)` };
        }
      }
    }

    const avgLineWr = orderedLineup.reduce((s, x) => s + x.wr_pct, 0) / Math.max(1, orderedLineup.length);
    const compBonus = (lineHasFrontline ? 2.5 : 0) + (lineHasAp ? 2.5 : 0);
    const fullLineWr = Math.min(76, Math.max(51, pyRound(avgLineWr * 0.65 + 21 + compBonus)));
    const compTraits = [
      lineHasFrontline ? "Frontline Engage Ready" : "Skirmish / Side-Lane Tempo",
      lineHasAp ? "Balanced AP + AD Damage" : "Physical Damage Focus"
    ];
    const stealCnt = orderedLineup.filter(s => String(s.tag || "").includes("STEAL")).length;
    compTraits.push(stealCnt ? `Steals ${stealCnt} Opponent Comfort Pick${stealCnt > 1 ? "s" : ""}` : "Adapts Live After Every Pick/Ban");

    const liveWholeLine = {
      full_line_wr: fullLineWr,
      comp_traits: compTraits,
      lineup: orderedLineup,
      bans: wholeBanLine,
      next_move: nextMove
    };

    let topCards = (turnInfo.action === "BAN" ? banCandidates : topPicks).slice(0, 3);
    if (turnInfo.action === "BAN" && turnInfo.actor === "C9") {
      const nonLineupBans = banCandidates.filter(b => !chosenLineupIds.has(b.id));
      if (nonLineupBans.length) topCards = nonLineupBans.slice(0, 3);
    }

    if (turnInfo.actor === "C9" && nextMove) {
      const pool = turnInfo.action === "BAN" ? banCandidates : pickCandidates;
      let matched = pool.find(c => c.id === nextMove.id);
      if (!matched && CHAMP_BY_ID[nextMove.id]) {
        const nCh = CHAMP_BY_ID[nextMove.id];
        const nWr = pyRound((nCh.global_wr || 0.52) * 100);
        matched = {
          id: nextMove.id, name: nCh.name, role: nextMove.role, player: nextMove.player || oppName,
          wr_pct: nWr, wr_swing: 4, icon: nCh.icon, splash: nCh.splash,
          badge: turnInfo.action === "BAN" ? `${nWr}% META WR` : `${nWr}% WR`,
          score: nWr, bullets: [`${nWr}% Pro Meta Win Rate`, "Synced with AI Suggestion plan"],
          bullet: nextMove.label || nCh.name
        };
      }
      if (matched) topCards = [matched].concat(topCards.filter(c => c.id !== matched.id)).slice(0, 3);
    } else if (turnInfo.actor === "OPPONENT" && opponentAiMove && CHAMP_BY_ID[opponentAiMove.champ_id]) {
      const oCh = CHAMP_BY_ID[opponentAiMove.champ_id];
      let oWr = pyRound((oCh.global_wr || 0.52) * 100);
      if (opponentAiMove.action === "PICK" && oppThreatLookup[opponentAiMove.champ_id]) {
        oWr = oppThreatLookup[opponentAiMove.champ_id].wr_pct;
      } else if (opponentAiMove.action === "BAN" && c9ComfortLookup[opponentAiMove.champ_id]) {
        oWr = pyRound(c9ComfortLookup[opponentAiMove.champ_id].wr * 100);
      }
      const oppCard = {
        id: opponentAiMove.champ_id, name: opponentAiMove.name, role: opponentAiMove.role,
        player: oppName, actor: "OPPONENT", wr_pct: oWr, wr_swing: 4,
        icon: oCh.icon, splash: oCh.splash, badge: `EXPECTED OPP ${opponentAiMove.action}`,
        score: oWr, bullets: [opponentAiMove.reason, `Expected ${oppName} ${opponentAiMove.action.toLowerCase()}`],
        bullet: `${oppName} expected ${opponentAiMove.action.toLowerCase()}: ${opponentAiMove.name}.`
      };
      topCards = [oppCard].concat(topCards.filter(c => c.id !== oppCard.id)).slice(0, 3);
    }

    const currentGameNum = trimmedPrev.length + 1;
    const seriesRoadmap = buildSeriesRoadmap(
      totalMatches, trimmedPrev, currentGameNum, c9Pools, oppPools, isSoft,
      liveWholeLine, oppPicksList, inGameUsed
    );

    const fmtLabel = totalMatches === 3 ? "BO3" : "BO5";
    const postSummary = [];
    if (turnInfo.complete) {
      postSummary.push(`Projected Match Win Rate: Cloud9 Kia ${projectedC9Wr}% vs ${oppName} ${100 - projectedC9Wr}%.`);
      const pinchedRoles = oppSlots
        .filter(s => !oppPools[s.role].picks.some(p => p.id === s.champ_id && (p.tier === "S" || p.tier === "A")))
        .map(s => s.player);
      if (pinchedRoles.length) {
        postSummary.push(`Denial Success: Forced ${pinchedRoles.slice(0, 2).join(", ")} off high-WR S/A comfort picks.`);
      } else {
        postSummary.push("Comfort Clash: Execute early river vision around top-WR lanes.");
      }
      if (currentGameNum < totalMatches) {
        postSummary.push(`Next ${fmtLabel} Step: Advance to Match ${currentGameNum + 1} (+${isSoft ? 5 : 10} new Fearless locks).`);
      } else {
        postSummary.push(`${fmtLabel} Decider Ready: Print stage card for final coach walkout.`);
      }
    }

    const c9PickSet = new Set(c9PicksList);
    const oppPickSet = new Set(oppPicksList);
    const banSet = new Set(allBans);
    const fearlessSet = new Set(fearlessLockedIds);

    return {
      data_source: "standalone_web_demo",
      fearless_mode: isSoft ? "SOFT" : "HARD",
      c9_locked_count: c9FearlessSet.size,
      opp_locked_count: oppFearlessSet.size,
      series_format: fmtLabel,
      total_matches: totalMatches,
      opponent_name: oppName,
      game_number: currentGameNum,
      effective_previous_games: trimmedPrev,
      valid_draft_actions: validDraftActions,
      c9_side: c9SideUp,
      opp_side: oppSideUp,
      projected_c9_wr: projectedC9Wr,
      wr_delta: wrDeltaNum >= 0 ? `+${wrDeltaNum}%` : `${wrDeltaNum}%`,
      turn: turnInfo,
      opponent_ai_move: opponentAiMove,
      best_move: topCards[0] || null,
      top_cards: topCards,
      live_whole_line: liveWholeLine,
      opening_advice: { highest_wr_bans: banCandidates.slice(0, 4), highest_wr_picks: topPicks.slice(0, 4) },
      denial_playbook: denialPlaybook,
      series_roadmap: seriesRoadmap,
      c9_slots: c9Slots,
      opp_slots: oppSlots,
      blue_bans: blueBans.map(cid => ({ id: cid, name: CHAMP_BY_ID[cid].name, icon: CHAMP_BY_ID[cid].icon })),
      red_bans: redBans.map(cid => ({ id: cid, name: CHAMP_BY_ID[cid].name, icon: CHAMP_BY_ID[cid].icon })),
      fearless_locked_count: fearlessLockedIds.length,
      fearless_locked: fearlessLockedIds.map(cid => ({ id: cid, name: CHAMP_BY_ID[cid].name, roles: CHAMP_BY_ID[cid].roles, game_tag: activeLockedMap[cid], icon: CHAMP_BY_ID[cid].icon })),
      unavailable_ids: Array.from(unavailable).sort(),
      pinch_alerts: pinchAlerts,
      recommended_bans: banCandidates.slice(0, 3),
      recommended_picks: topPicks,
      post_summary: postSummary,
      available_champions: CHAMPIONS.map(c => ({
        id: c.id, name: c.name, roles: c.roles, wr_pct: pyRound((c.global_wr || 0.51) * 100), icon: c.icon,
        locked_fearless: fearlessSet.has(c.id),
        locked_by_game: activeLockedMap[c.id] || null,
        status: fearlessSet.has(c.id) ? "FEARLESS_LOCKED" : (banSet.has(c.id) ? "BANNED" : (c9PickSet.has(c.id) ? "PICKED_C9" : (oppPickSet.has(c.id) ? "PICKED_OPP" : "AVAILABLE"))),
        unavailable: unavailable.has(c.id)
      }))
    };
  }

  function simulateSingleMatch(opponentId, previousGames, c9Side, startingActions, seriesFormat, fearlessMode, gameNumber) {
    const rawList = Array.isArray(startingActions) ? startingActions : [];
    let actions = rawList.filter(a => a && typeof a === "object" && a.champ_id).map(a => ({
      side: String(a.side || "").toUpperCase(),
      action: String(a.action || "").toUpperCase(),
      champ_id: String(a.champ_id)
    }));
    if (actions.length > 0) {
      const st0 = analyzeDraft({ opponent_id: opponentId, previous_games: previousGames, c9_side: c9Side, draft_actions: actions, series_format: seriesFormat, fearless_mode: fearlessMode, game_number: gameNumber });
      actions = st0.valid_draft_actions.slice();
      if (actions.length >= 20) actions = [];
    }
    for (let step = 0; step < 20; step++) {
      if (actions.length >= 20) break;
      const st = analyzeDraft({ opponent_id: opponentId, previous_games: previousGames, c9_side: c9Side, draft_actions: actions, series_format: seriesFormat, fearless_mode: fearlessMode, game_number: gameNumber });
      actions = st.valid_draft_actions.slice();
      if (st.turn.complete) break;
      const unavail = new Set(st.unavailable_ids);
      let chosen = null;
      if (st.turn.actor === "C9") {
        chosen = st.live_whole_line?.next_move?.id;
        if (!chosen || unavail.has(chosen)) chosen = (st.top_cards.find(c => !unavail.has(c.id)) || {}).id;
      } else {
        chosen = st.opponent_ai_move?.champ_id;
      }
      if (!chosen || unavail.has(chosen)) chosen = (st.available_champions.find(c => !c.unavailable) || {}).id;
      if (!chosen) break;
      actions.push({ side: st.turn.side, action: st.turn.action, champ_id: chosen });
    }
    const finalSt = analyzeDraft({ opponent_id: opponentId, previous_games: previousGames, c9_side: c9Side, draft_actions: actions, series_format: seriesFormat, fearless_mode: fearlessMode, game_number: gameNumber });
    const c9Bans = finalSt.c9_side === "BLUE" ? finalSt.blue_bans : finalSt.red_bans;
    const oppBans = finalSt.c9_side === "BLUE" ? finalSt.red_bans : finalSt.blue_bans;
    return {
      game_number: finalSt.game_number,
      c9_side: finalSt.c9_side,
      fearless_locked_count: finalSt.fearless_locked_count,
      c9_locked_count: finalSt.c9_locked_count,
      opp_locked_count: finalSt.opp_locked_count,
      projected_c9_wr: finalSt.projected_c9_wr,
      wr_delta: finalSt.wr_delta,
      draft_actions: finalSt.valid_draft_actions,
      previous_games_before: finalSt.effective_previous_games.slice(),
      history_entry: {
        game: finalSt.game_number,
        c9_picks: finalSt.c9_slots.map(s => s.champ_id).filter(Boolean),
        opp_picks: finalSt.opp_slots.map(s => s.champ_id).filter(Boolean),
        c9_bans: c9Bans.map(b => b.id),
        bans: finalSt.blue_bans.concat(finalSt.red_bans).map(b => b.id)
      },
      c9_slots: finalSt.c9_slots,
      opp_slots: finalSt.opp_slots,
      c9_bans: c9Bans,
      opp_bans: oppBans,
      blue_bans: finalSt.blue_bans,
      red_bans: finalSt.red_bans,
      comp_traits: finalSt.live_whole_line.comp_traits,
      post_summary: finalSt.post_summary,
      final_state: finalSt
    };
  }

  function autoSimulateScope(body) {
    const safeBody = (body && typeof body === "object") ? body : {};
    const scope = ["CURRENT", "BO3", "BO5"].includes(String(safeBody.scope || "").toUpperCase()) ? String(safeBody.scope).toUpperCase() : "CURRENT";
    const mode = String(safeBody.fearless_mode || "HARD").toUpperCase() === "SOFT" ? "SOFT" : "HARD";
    const side = String(safeBody.c9_side || "BLUE").toUpperCase() === "RED" ? "RED" : "BLUE";
    const matches = [];
    let completedHistory = [];
    if (scope === "CURRENT") {
      const fmt = String(safeBody.series_format || "BO5").toUpperCase() === "BO3" ? "BO3" : "BO5";
      const prev = sanitizePreviousGames(safeBody.previous_games).slice(0, fmt === "BO3" ? 2 : 4);
      const m = simulateSingleMatch(safeBody.opponent_id, prev, side, safeBody.draft_actions, fmt, mode, safeBody.game_number);
      matches.push(m);
      completedHistory = m.previous_games_before.concat([m.history_entry]);
    } else {
      const total = scope === "BO3" ? 3 : 5;
      let prev = [];
      for (let i = 0; i < total; i++) {
        const m = simulateSingleMatch(safeBody.opponent_id, prev, side, [], scope, mode);
        matches.push(m);
        prev = prev.concat([m.history_entry]);
      }
      completedHistory = prev;
    }
    const uniqueC9 = new Set(matches.flatMap(m => m.history_entry.c9_picks)).size;
    const uniqueTotal = new Set(matches.flatMap(m => m.history_entry.c9_picks.concat(m.history_entry.opp_picks))).size;
    const avgWr = pyRound(matches.reduce((s, m) => s + m.projected_c9_wr, 0) / Math.max(1, matches.length));
    return {
      scope,
      series_format: scope === "CURRENT" ? (String(safeBody.series_format || "BO5").toUpperCase() === "BO3" ? "BO3" : "BO5") : scope,
      fearless_mode: mode,
      c9_side: side,
      opponent_name: matches[matches.length - 1].final_state.opponent_name,
      matches_simulated: matches.length,
      total_turns_simulated: matches.reduce((s, m) => s + m.draft_actions.length, 0),
      average_c9_wr: avgWr,
      c9_favored_games: matches.filter(m => m.projected_c9_wr >= 50).length,
      unique_c9_picks: uniqueC9,
      unique_total_picks: uniqueTotal,
      matches,
      completed_history: completedHistory,
      final_state: matches[matches.length - 1].final_state
    };
  }

  function handle(url, options) {
    const u = new URL(url, "http://localhost");
    const path = u.pathname;
    let body = {};
    if (options && options.body) {
      try { body = JSON.parse(options.body) || {}; } catch (e) { body = {}; }
    }

    if (path === "/api/status") {
      return {
        app: "RiftBrief",
        standalone_web_demo: true,
        stl_corpus: { available: false, series_indexed: Object.keys(OPPONENT_PROFILES).length, c9_kia_games: 34 },
        opponents: Object.values(OPPONENT_PROFILES).map(p => ({
          id: p.id, name: p.name, raw_name: p.raw_name, region: p.region, games_count: p.matches_analyzed
        })),
        champion_count: CHAMPIONS.length
      };
    }
    if (path === "/api/scouting") {
      return buildMacroScoutingBrief(u.searchParams.get("opponent") || "tl_lta");
    }
    if (path === "/api/series_list") {
      const oppId = u.searchParams.get("opponent") || "tl_lta";
      const prof = OPPONENT_PROFILES[oppId] || OPPONENT_PROFILES.tl_lta;
      return {
        series: [{ series_id: `demo_${prof.id}`, label: `Sample Bo5 • Cloud9 vs ${prof.raw_name}`, games_count: prof.sample_bo5_history.length }]
      };
    }
    if (path === "/api/series_history") {
      const oppId = u.searchParams.get("opponent") || "tl_lta";
      const prof = OPPONENT_PROFILES[oppId] || OPPONENT_PROFILES.tl_lta;
      return { series_id: u.searchParams.get("series_id") || `demo_${prof.id}`, games: prof.sample_bo5_history };
    }
    if (path === "/api/draft/analyze") {
      return analyzeDraft(body);
    }
    if (path === "/api/draft/auto_simulate") {
      return autoSimulateScope(body);
    }
    return { error: "Not found" };
  }

  const api = { handle };
  if (typeof window !== "undefined") window.RiftBriefStandalone = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})();
