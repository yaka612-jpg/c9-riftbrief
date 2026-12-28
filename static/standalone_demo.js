/* Client-side standalone demo engine for static hosting (e.g. GitHub Pages).
 * Activates ONLY when the Python server (/api/status) is unreachable.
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

  const CURATED_MAP = {};
  CURATED_CHAMPIONS.forEach(c => { CURATED_MAP[c.id] = c; });

  const CHAMPIONS = Object.keys(SLUG_TO_DDRAGON_ID).sort().map(slug => {
    const base = CURATED_MAP[slug] || {
      id: slug,
      name: SLUG_TO_DISPLAY_NAME[slug] || SLUG_TO_DDRAGON_ID[slug],
      roles: EXTRA_ROLE_DEFAULTS[slug] || ["MID"],
      tags: [],
      counters: [],
      synergy: []
    };
    return Object.assign({}, base, {
      global_wr: 0.51,
      icon: champIconUrl(slug),
      splash: champSplashUrl(slug)
    });
  });

  const CHAMP_BY_ID = {};
  CHAMPIONS.forEach(c => { CHAMP_BY_ID[c.id] = c; });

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
      player_pools: {
        TOP: { player: "Impact", drop_off_wr: 0.38, picks: [{ id: "rumble", games: 7, wr: 0.71, tier: "S" }, { id: "ksante", games: 6, wr: 0.67, tier: "S" }, { id: "renekton", games: 3, wr: 0.66, tier: "A" }, { id: "ornn", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "UmTi", drop_off_wr: 0.35, picks: [{ id: "skarner", games: 6, wr: 0.67, tier: "S" }, { id: "sejuani", games: 5, wr: 0.60, tier: "S" }, { id: "maokai", games: 4, wr: 0.75, tier: "S" }, { id: "xinzhao", games: 3, wr: 0.33, tier: "B" }] },
        MID: { player: "APA", drop_off_wr: 0.36, picks: [{ id: "taliyah", games: 7, wr: 0.71, tier: "S" }, { id: "azir", games: 4, wr: 0.50, tier: "A" }, { id: "orianna", games: 4, wr: 0.50, tier: "A" }, { id: "yone", games: 3, wr: 0.33, tier: "B" }] },
        BOT: { player: "Yeon", drop_off_wr: 0.48, picks: [{ id: "kalista", games: 6, wr: 0.83, tier: "S" }, { id: "varus", games: 5, wr: 0.60, tier: "A" }, { id: "kaisa", games: 4, wr: 0.75, tier: "S" }, { id: "ezreal", games: 3, wr: 0.67, tier: "A" }] },
        SUP: { player: "CoreJJ", drop_off_wr: 0.40, picks: [{ id: "rell", games: 6, wr: 0.67, tier: "S" }, { id: "renataglasc", games: 5, wr: 0.80, tier: "S" }, { id: "rakan", games: 4, wr: 0.50, tier: "A" }, { id: "nautilus", games: 3, wr: 0.33, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["gnar", "vi", "ahri", "xayah", "rakan"], opp_picks: ["ksante", "skarner", "orianna", "varus", "rell"] },
        { game: 2, winner: "Team Liquid", c9_picks: ["jax", "wukong", "viktor", "jinx", "braum"], opp_picks: ["rumble", "maokai", "taliyah", "kalista", "renataglasc"] },
        { game: 3, winner: "Cloud9 Kia", c9_picks: ["ambessa", "xinzhao", "aurora", "missfortune", "leona"], opp_picks: ["ornn", "sejuani", "azir", "ezreal", "nautilus"] }
      ]
    },
    fly_lta: {
      id: "fly_lta",
      name: "FlyQuest (Sample Snapshot)",
      raw_name: "FlyQuest",
      region: "Sample Pro Snapshot",
      matches_analyzed: 16,
      player_pools: {
        TOP: { player: "Bwipo", drop_off_wr: 0.39, picks: [{ id: "renekton", games: 6, wr: 0.67, tier: "S" }, { id: "ambessa", games: 5, wr: 0.60, tier: "S" }, { id: "ornn", games: 4, wr: 0.75, tier: "A" }, { id: "rumble", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "Inspired", drop_off_wr: 0.37, picks: [{ id: "sejuani", games: 6, wr: 0.72, tier: "S" }, { id: "wukong", games: 5, wr: 0.60, tier: "S" }, { id: "vi", games: 4, wr: 0.50, tier: "A" }, { id: "nidalee", games: 2, wr: 0.50, tier: "B" }] },
        MID: { player: "Quad", drop_off_wr: 0.38, picks: [{ id: "orianna", games: 7, wr: 0.71, tier: "S" }, { id: "viktor", games: 5, wr: 0.60, tier: "S" }, { id: "azir", games: 3, wr: 0.67, tier: "A" }, { id: "ahri", games: 2, wr: 0.50, tier: "B" }] },
        BOT: { player: "Massu", drop_off_wr: 0.41, picks: [{ id: "varus", games: 6, wr: 0.67, tier: "S" }, { id: "xayah", games: 5, wr: 0.80, tier: "S" }, { id: "kaisa", games: 4, wr: 0.50, tier: "A" }, { id: "jinx", games: 2, wr: 0.50, tier: "B" }] },
        SUP: { player: "Busio", drop_off_wr: 0.39, picks: [{ id: "rakan", games: 6, wr: 0.75, tier: "S" }, { id: "rell", games: 5, wr: 0.60, tier: "A" }, { id: "braum", games: 3, wr: 0.67, tier: "A" }, { id: "poppy", games: 2, wr: 0.50, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["rumble", "vi", "ahri", "kalista", "renataglasc"], opp_picks: ["ornn", "sejuani", "viktor", "varus", "braum"] },
        { game: 2, winner: "FlyQuest", c9_picks: ["gnar", "skarner", "taliyah", "ezreal", "leona"], opp_picks: ["renekton", "wukong", "orianna", "xayah", "rakan"] }
      ]
    },
    "100t_lta": {
      id: "100t_lta",
      name: "100 Thieves (Sample Snapshot)",
      raw_name: "100 Thieves",
      region: "Sample Pro Snapshot",
      matches_analyzed: 15,
      player_pools: {
        TOP: { player: "Sniper", drop_off_wr: 0.35, picks: [{ id: "jax", games: 6, wr: 0.67, tier: "S" }, { id: "ambessa", games: 5, wr: 0.80, tier: "S" }, { id: "ksante", games: 4, wr: 0.50, tier: "A" }, { id: "gnar", games: 2, wr: 0.50, tier: "B" }] },
        JGL: { player: "River", drop_off_wr: 0.36, picks: [{ id: "wukong", games: 6, wr: 0.67, tier: "S" }, { id: "xinzhao", games: 5, wr: 0.60, tier: "A" }, { id: "vi", games: 4, wr: 0.75, tier: "S" }, { id: "maokai", games: 2, wr: 0.50, tier: "B" }] },
        MID: { player: "Quid", drop_off_wr: 0.37, picks: [{ id: "aurora", games: 6, wr: 0.75, tier: "S" }, { id: "yone", games: 5, wr: 0.60, tier: "S" }, { id: "ahri", games: 4, wr: 0.50, tier: "A" }, { id: "taliyah", games: 2, wr: 0.50, tier: "B" }] },
        BOT: { player: "FBI", drop_off_wr: 0.40, picks: [{ id: "kaisa", games: 6, wr: 0.67, tier: "S" }, { id: "missfortune", games: 5, wr: 0.60, tier: "A" }, { id: "kalista", games: 4, wr: 0.50, tier: "A" }, { id: "varus", games: 2, wr: 0.50, tier: "B" }] },
        SUP: { player: "Eyla", drop_off_wr: 0.36, picks: [{ id: "nautilus", games: 6, wr: 0.67, tier: "S" }, { id: "leona", games: 5, wr: 0.60, tier: "A" }, { id: "rell", games: 4, wr: 0.50, tier: "A" }, { id: "braum", games: 2, wr: 0.50, tier: "B" }] }
      },
      sample_bo5_history: [
        { game: 1, winner: "Cloud9 Kia", c9_picks: ["ksante", "skarner", "orianna", "xayah", "rakan"], opp_picks: ["jax", "wukong", "aurora", "kaisa", "nautilus"] },
        { game: 2, winner: "100 Thieves", c9_picks: ["rumble", "sejuani", "taliyah", "varus", "braum"], opp_picks: ["ambessa", "vi", "yone", "missfortune", "leona"] }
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

  function shrunkWr(rawWr, games, globalWr = 0.51) {
    return (rawWr * games + 2.5 * globalWr) / (games + 2.5);
  }

  function computeFearlessLockedMap(previousGames, sideFilter) {
    const map = {};
    (previousGames || []).forEach((g, idx) => {
      const gTag = `G${g.game || idx + 1}`;
      let seq = [];
      if (sideFilter === "C9") seq = g.c9_picks || [];
      else if (sideFilter === "OPP") seq = g.opp_picks || [];
      else seq = [].concat(g.c9_picks || [], g.opp_picks || []);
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

  function buildSeriesRoadmap(totalMatches, previousGames, currentGameNum, c9Pools, oppPools, isSoft, liveSuggestion, currentOppPicks, currentInGameUsed) {
    const roadmap = [];
    const burnedC9 = new Set();
    const burnedOpp = new Set();

    for (let idx = 0; idx < Math.min(previousGames.length, totalMatches); idx++) {
      const g = previousGames[idx];
      const mNum = idx + 1;
      const c9P = (g.c9_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      const oppP = (g.opp_picks || []).filter(cid => CHAMP_BY_ID[cid]);
      const gBans = (g.bans || []).filter(cid => CHAMP_BY_ID[cid]);
      if (isSoft) {
        c9P.forEach(c => burnedC9.add(c));
        oppP.forEach(c => burnedOpp.add(c));
      } else {
        c9P.concat(oppP).forEach(c => { burnedC9.add(c); burnedOpp.add(c); });
      }
      const perGameLock = isSoft ? 5 : 10;
      const compRoles = assignPicksToRoles(c9P.slice(0, 5), c9Pools);
      roadmap.push({
        match_number: mNum,
        status: "COMPLETED",
        locked_before: (mNum - 1) * perGameLock,
        projected_wr: 55,
        headline: `Match ${mNum} Completed — ${isSoft ? "5/Team" : "10"} Champions Locked`,
        deny_goal: `Locked out picks from returning in Matches ${mNum + 1}–${totalMatches}.`,
        bans: (gBans.slice(0, 3).length ? gBans.slice(0, 3) : oppP.slice(0, 3)).map(cid => ({
          id: cid, name: CHAMP_BY_ID[cid].name, role: CHAMP_BY_ID[cid].roles[0], icon: CHAMP_BY_ID[cid].icon, wr_pct: 52
        })),
        picks: ROLES.filter(r => compRoles[r]).map(r => {
          const cid = compRoles[r];
          return {
            id: cid, name: CHAMP_BY_ID[cid].name, role: r,
            player: c9Pools[r].player, icon: CHAMP_BY_ID[cid].icon, wr_pct: 54
          };
        })
      });
    }

    for (let mNum = roadmap.length + 1; mNum <= totalMatches; mNum++) {
      const lockedBefore = burnedC9.size;
      if (mNum === currentGameNum && liveSuggestion) {
        const matchPicks = (liveSuggestion.lineup || []).map(s => ({
          id: s.id, name: s.name, role: s.role, player: s.player, icon: s.icon, wr_pct: s.wr_pct, locked: Boolean(s.locked)
        }));
        const matchPickIds = new Set(matchPicks.map(p => p.id));
        const matchBans = (liveSuggestion.bans || []).slice(0, 5).map(b => ({
          id: b.id, name: b.name, role: b.role, icon: b.icon, wr_pct: b.wr_pct, locked: Boolean(b.locked)
        }));
        const matchBanIds = new Set(matchBans.map(b => b.id));
        const simOppIds = new Set((currentOppPicks || []).filter(cid => CHAMP_BY_ID[cid]));
        const oppFilledNow = new Set(Object.keys(assignPicksToRoles(Array.from(simOppIds), oppPools)));
        const blockedNow = new Set([...Array.from(currentInGameUsed || []), ...matchPickIds, ...matchBanIds]);

        ROLES.forEach(r => {
          if (oppFilledNow.has(r)) return;
          for (const p of oppPools[r].picks) {
            if (!burnedOpp.has(p.id) && !blockedNow.has(p.id) && !simOppIds.has(p.id)) {
              simOppIds.add(p.id);
              break;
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
        roadmap.push({
          match_number: mNum,
          status: "CURRENT",
          synced_live: true,
          locked_before: lockedBefore,
          projected_wr: liveSuggestion.full_line_wr || 56,
          headline: `Match ${mNum}: Live Synced AI Suggestion`,
          deny_goal: mNum < totalMatches
            ? `Synced with current match board (${lockedCnt}/5 C9 picks locked; carries locks into Matches ${mNum + 1}–${totalMatches}).`
            : `Synced with current decider board (${lockedCnt}/5 C9 picks locked).`,
          bans: matchBans.slice(0, 3),
          all_bans: matchBans,
          picks: matchPicks
        });
        continue;
      }

      const roleVuln = ROLES.map(r => {
        const remSa = oppPools[r].picks.filter(p => (p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id));
        const topWr = remSa.length ? remSa[0].wr : oppPools[r].drop_off_wr;
        return { count: remSa.length, topWr, role: r };
      }).sort((a, b) => (a.count - b.count) || (b.topWr - a.topWr));
      const chokeRole = roleVuln[0].role;
      const chokePlayer = oppPools[chokeRole].player;

      const banPool = [];
      ROLES.forEach(r => {
        const rem = oppPools[r].picks.filter(p => !burnedOpp.has(p.id));
        const saCnt = rem.filter(p => p.tier === "S" || p.tier === "A").length;
        rem.forEach(p => {
          const est = shrunkWr(p.wr, p.games, 0.51);
          const boost = (r === chokeRole && saCnt <= 2) ? 0.14 : (saCnt === 1 ? 0.08 : 0);
          banPool.push({ val: est + boost, cid: p.id, role: r, wr_pct: Math.round(est * 100) });
        });
      });
      banPool.sort((a, b) => b.val - a.val);

      const matchBans = [];
      const matchBanIds = new Set();
      for (const b of banPool) {
        if (!matchBanIds.has(b.cid)) {
          matchBans.push({ id: b.cid, name: CHAMP_BY_ID[b.cid].name, role: b.role, icon: CHAMP_BY_ID[b.cid].icon, wr_pct: b.wr_pct });
          matchBanIds.add(b.cid);
        }
        if (matchBans.length === 3) break;
      }

      const matchPicks = [];
      const matchPickIds = new Set();
      const oppSaAll = new Set();
      ROLES.forEach(r => oppPools[r].picks.forEach(p => {
        if ((p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id)) oppSaAll.add(p.id);
      }));

      ROLES.forEach(r => {
        const cands = c9Pools[r].picks.slice();
        const known = new Set(cands.map(p => p.id));
        CHAMPIONS.forEach(c => {
          if (c.roles.includes(r) && !known.has(c.id)) cands.push({ id: c.id, games: 2, wr: 0.51, tier: "B" });
        });
        let best = null;
        cands.forEach(p => {
          if (burnedC9.has(p.id) || matchBanIds.has(p.id) || matchPickIds.has(p.id)) return;
          const est = shrunkWr(p.wr, p.games, 0.51);
          const val = est + (oppSaAll.has(p.id) ? 0.06 : 0);
          if (!best || val > best.val) best = { val, cid: p.id, wr_pct: Math.round(est * 100) };
        });
        if (best) {
          matchPickIds.add(best.cid);
          matchPicks.push({
            id: best.cid, name: CHAMP_BY_ID[best.cid].name, role: r,
            player: c9Pools[r].player, icon: CHAMP_BY_ID[best.cid].icon, wr_pct: best.wr_pct
          });
        }
      });

      const simOppIds = new Set();
      ROLES.forEach(r => {
        for (const p of oppPools[r].picks) {
          if (!burnedOpp.has(p.id) && !matchBanIds.has(p.id) && !matchPickIds.has(p.id) && !simOppIds.has(p.id)) {
            simOppIds.add(p.id);
            break;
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

      const avgWr = matchPicks.reduce((s, x) => s + x.wr_pct, 0) / Math.max(1, matchPicks.length);
      const projWr = Math.min(74, Math.max(53, Math.round(avgWr * 0.55 + 24 + Math.min(8, (mNum - 1) * 2))));
      const remAfter = oppPools[chokeRole].picks.filter(p => (p.tier === "S" || p.tier === "A") && !burnedOpp.has(p.id) && !matchBanIds.has(p.id)).length;

      roadmap.push({
        match_number: mNum,
        status: mNum === currentGameNum ? "CURRENT" : "UPCOMING",
        locked_before: lockedBefore,
        projected_wr: projWr,
        headline: `Match ${mNum}: Planned Fearless Lineup`,
        deny_goal: `Target ${chokePlayer} (${chokeRole}) → leaves ${remAfter} S/A comfort picks (${Math.round(oppPools[chokeRole].drop_off_wr * 100)}% fallback WR).`,
        bans: matchBans,
        picks: matchPicks
      });
    }
    return roadmap;
  }

  function analyzeDraft(body) {
    const profile = OPPONENT_PROFILES[body.opponent_id] || OPPONENT_PROFILES.tl_lta;
    const oppPools = profile.player_pools;
    const oppName = profile.raw_name || profile.name;
    const c9Pools = buildC9Pools();

    const totalMatches = String(body.series_format || "BO5").toUpperCase() === "BO3" ? 3 : 5;
    const trimmedPrev = (body.previous_games || []).slice(0, totalMatches - 1);
    const isSoft = String(body.fearless_mode || "HARD").toUpperCase() === "SOFT";
    const c9SideUp = String(body.c9_side || "BLUE").toUpperCase() === "RED" ? "RED" : "BLUE";
    const oppSideUp = c9SideUp === "RED" ? "BLUE" : "RED";

    const mutualMap = computeFearlessLockedMap(trimmedPrev, "BOTH");
    const c9OnlyMap = computeFearlessLockedMap(trimmedPrev, "C9");
    const oppOnlyMap = computeFearlessLockedMap(trimmedPrev, "OPP");

    const c9FearlessSet = new Set(Object.keys(isSoft ? c9OnlyMap : mutualMap));
    const oppFearlessSet = new Set(Object.keys(isSoft ? oppOnlyMap : mutualMap));

    const blueBans = [], redBans = [], bluePicks = [], redPicks = [];
    const seenInDraft = new Set();
    let validIdx = 0;
    (body.draft_actions || []).forEach(act => {
      if (validIdx >= 20 || !act || typeof act !== "object") return;
      const cid = String(act.champ_id || "");
      if (!cid || !CHAMP_BY_ID[cid] || seenInDraft.has(cid)) return;
      seenInDraft.add(cid);
      const [side, kind] = PRO_DRAFT_SEQUENCE[validIdx];
      validIdx += 1;
      if (kind === "BAN") (side === "BLUE" ? blueBans : redBans).push(cid);
      else (side === "BLUE" ? bluePicks : redPicks).push(cid);
    });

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

    const c9ComfortLookup = {};
    ROLES.forEach(r => c9Pools[r].picks.forEach(p => {
      c9ComfortLookup[p.id] = { player: c9Pools[r].player, wr: shrunkWr(p.wr, p.games, 0.51), games: p.games };
    }));

    const banCandidates = [];
    ROLES.forEach(role => {
      if (oppFilled.has(role)) return;
      const rInfo = oppPools[role];
      const rem = rInfo.picks.filter(p => !oppUnavailable.has(p.id) && CHAMP_BY_ID[p.id]);
      const saRem = rem.filter(p => p.tier === "S" || p.tier === "A");
      rem.forEach(p => {
        const ch = CHAMP_BY_ID[p.id];
        const est = shrunkWr(p.wr, p.games, 0.51);
        const wrPct = Math.round(est * 100);
        const dropPct = Math.round(rInfo.drop_off_wr * 100);
        const wrSwing = Math.max(3, Math.round((est - rInfo.drop_off_wr) * 32));
        const isLastPinch = saRem.length === 1 && (p.tier === "S" || p.tier === "A");
        const isDoublePinch = saRem.length === 2 && (p.tier === "S" || p.tier === "A");
        const score = est * 70 + Math.min(p.games, 12) * 2.2 + (isLastPinch ? 24 : (isDoublePinch ? 10 : 0));
        const b1 = `${rInfo.player}: ${wrPct}% Win Rate (${p.games}G)`;
        const b2 = isLastPinch ? `Chokes ${role} to ${dropPct}% WR (+${wrSwing}% C9 edge)` : `Blocks +${wrSwing}% opponent win spike`;
        banCandidates.push({
          id: p.id, name: ch.name, role, player: rInfo.player, wr_pct: wrPct, wr_swing: wrSwing,
          icon: ch.icon, splash: ch.splash, badge: isLastPinch ? `${wrPct}% WR • PINCH` : `${wrPct}% OPP WR`,
          score: Number(score.toFixed(1)), bullets: [b1, b2]
        });
      });
    });
    if (banCandidates.length < 12) {
      for (const c of CHAMPIONS) {
        if (!oppUnavailable.has(c.id) && !banCandidates.some(b => b.id === c.id)) {
          const gPct = Math.round((c.global_wr || 0.52) * 100);
          banCandidates.push({
            id: c.id, name: c.name, role: c.roles[0], player: oppName, wr_pct: gPct, wr_swing: 4,
            icon: c.icon, splash: c.splash, badge: `${gPct}% META WR`,
            score: gPct, bullets: [`${gPct}% Pro Meta Win Rate`, "Blocks late counter-pick"]
          });
        }
        if (banCandidates.length >= 12) break;
      }
    }
    banCandidates.sort((a, b) => b.score - a.score);

    const pickCandidates = [];
    const c9HasAp = c9PicksList.some(c => (CHAMP_BY_ID[c]?.tags || []).includes("ap"));
    const c9HasFrontline = c9PicksList.some(c => (CHAMP_BY_ID[c]?.tags || []).includes("frontline"));

    ROLES.forEach(role => {
      if (c9Filled.has(role)) return;
      const c9Role = c9Pools[role];
      const pool = c9Role.picks.slice();
      const known = new Set(pool.map(p => p.id));
      CHAMPIONS.forEach(c => {
        if (c.roles.includes(role) && !known.has(c.id)) pool.push({ id: c.id, games: 2, wr: 0.51, tier: "B" });
      });
      const oppRoleSa = {};
      oppPools[role].picks.forEach(op => { if (op.tier === "S" || op.tier === "A") oppRoleSa[op.id] = op; });

      const availPool = pool.filter(p => !c9Unavailable.has(p.id) && CHAMP_BY_ID[p.id]);
      availPool.slice(0, 16).forEach((p, rankIdx) => {
        const ch = CHAMP_BY_ID[p.id];
        const est = shrunkWr(p.wr, p.games, 0.51);
        const wrPct = Math.round(est * 100);
        let score = est * 76 + Math.min(p.games, 10) * 1.8 - rankIdx * 1.6;
        const b1 = `${c9Role.player}: ${wrPct}% Win Rate (${p.games}G)`;
        let b2 = `Highest-WR available ${role} comfort`;
        const isSteal = Boolean(oppRoleSa[p.id]) && !oppFilled.has(role);
        let badge = `${wrPct}% WR`;
        const ctrs = oppPicksList.filter(e => (ch.counters || []).includes(e)).map(e => CHAMP_BY_ID[e].name);
        const syns = c9PicksList.filter(a => (ch.synergy || []).includes(a)).map(a => CHAMP_BY_ID[a].name);

        if (isSteal) {
          const oppWr = Math.round(shrunkWr(oppRoleSa[p.id].wr, oppRoleSa[p.id].games, 0.51) * 100);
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
          icon: ch.icon, splash: ch.splash, badge, score: Number(score.toFixed(1)), bullets: [b1, b2]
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

    const denialPlaybook = [];
    const unfilledOppRoles = ROLES.filter(r => !oppFilled.has(r));
    if (unfilledOppRoles.length) {
      const rankings = unfilledOppRoles.map(r => {
        const remSa = oppPools[r].picks.filter(p => (p.tier === "S" || p.tier === "A") && !oppUnavailable.has(p.id));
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
          ? `${targets.map(t => `${t.how} ${t.name}`).join(" + ")} → ${oppPools[top.role].player} drops to ${Math.round(top.drop * 100)}% WR off-comfort fallback.`
          : `${oppPools[top.role].player} has 0 S/A picks left (${Math.round(top.drop * 100)}% WR) — focus bans on other lanes.`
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
    const jb = banCandidates.find(b => b.role === "JGL" || b.role === "SUP") || banCandidates[0];
    if (jb) {
      denialPlaybook.push({
        tag: "3. BREAK ENGAGE ENGINE",
        title: `Cut ${jb.name} (${jb.role} Setup)`,
        targets: [{ id: jb.id, name: jb.name, icon: jb.icon, how: "BAN" }],
        summary: `Stops ${jb.player} (${jb.wr_pct}% WR) from enabling ${oppName}'s mid/bot carries.`
      });
    }

    let projWr = c9SideUp === "BLUE" ? 52.0 : 50.5;
    c9PicksList.forEach(cid => {
      projWr += ((c9ComfortLookup[cid] ? c9ComfortLookup[cid].wr : 0.51) - 0.50) * 26.0;
    });
    oppPicksList.forEach(cid => {
      let oppWr = 0.50;
      ROLES.forEach(r => oppPools[r].picks.forEach(p => { if (p.id === cid) oppWr = shrunkWr(p.wr, p.games, 0.51); }));
      projWr -= (oppWr - 0.50) * 22.0;
    });
    const projectedC9Wr = Math.min(78, Math.max(34, Math.round(projWr)));
    const wrDeltaNum = projectedC9Wr - 50;

    let opponentAiMove = null;
    if (!turnInfo.complete && turnInfo.actor === "OPPONENT") {
      if (turnInfo.action === "BAN") {
        const pool = [];
        ROLES.forEach(r => {
          if (c9Filled.has(r)) return;
          c9Pools[r].picks.slice(0, 5).forEach((p, idx) => {
            if (c9Unavailable.has(p.id)) return;
            const est = shrunkWr(p.wr, p.games, 0.51);
            pool.push({ sc: est * 55 + Math.min(p.games, 10) * 2.4 - idx * 2, id: p.id, role: r, why: `Respect-ban vs ${c9Pools[r].player}` });
          });
        });
        pool.sort((a, b) => b.sc - a.sc);
        const chId = pool[0] ? pool[0].id : CHAMPIONS.find(c => !unavailable.has(c.id)).id;
        opponentAiMove = { side: oppSideUp, action: "BAN", champ_id: chId, name: CHAMP_BY_ID[chId].name, role: pool[0]?.role || "MID", reason: pool[0]?.why || "Meta ban" };
      } else {
        const pool = [];
        ROLES.forEach(r => {
          if (oppFilled.has(r)) return;
          const rem = oppPools[r].picks.filter(p => !oppUnavailable.has(p.id));
          const saRem = rem.filter(p => p.tier === "S" || p.tier === "A");
          rem.forEach((p, idx) => {
            const est = shrunkWr(p.wr, p.games, 0.51);
            pool.push({ sc: est * 52 + Math.min(p.games, 10) * 2.4 + (saRem.length === 1 ? 14 : 0) - idx * 2.5, id: p.id, role: r, why: `${oppPools[r].player} comfort pick` });
          });
          if (!rem.length) {
            const fb = CHAMPIONS.find(c => c.roles.includes(r) && !oppUnavailable.has(c.id));
            if (fb) pool.push({ sc: 25, id: fb.id, role: r, why: `${oppPools[r].player} fallback ${r}` });
          }
        });
        pool.sort((a, b) => b.sc - a.sc);
        const chId = pool[0] ? pool[0].id : CHAMPIONS.find(c => !unavailable.has(c.id)).id;
        opponentAiMove = { side: oppSideUp, action: "PICK", champ_id: chId, name: CHAMP_BY_ID[chId].name, role: pool[0]?.role || "MID", reason: pool[0]?.why || "Flex pick" };
      }
    }

    const c9Slots = [], oppSlots = [];
    ROLES.forEach(role => {
      const c9Cid = c9RoleAssign[role] || null;
      const c9Ch = c9Cid ? CHAMP_BY_ID[c9Cid] : null;
      c9Slots.push({
        role, player: c9Pools[role].player, picked: Boolean(c9Ch), champ_id: c9Cid,
        champ_name: c9Ch ? c9Ch.name : null,
        wr_pct: c9Cid ? Math.round((c9ComfortLookup[c9Cid]?.wr || 0.52) * 100) : null,
        icon: c9Ch ? c9Ch.icon : null, splash: c9Ch ? c9Ch.splash : null
      });
      const oppCid = oppRoleAssign[role] || null;
      const oppCh = oppCid ? CHAMP_BY_ID[oppCid] : null;
      const oppRemSa = oppPools[role].picks.filter(p => (p.tier === "S" || p.tier === "A") && !oppUnavailable.has(p.id));
      oppSlots.push({
        role, player: oppPools[role].player, picked: Boolean(oppCh), champ_id: oppCid,
        champ_name: oppCh ? oppCh.name : null, icon: oppCh ? oppCh.icon : null, splash: oppCh ? oppCh.splash : null,
        remaining_sa: oppRemSa.length,
        pool_state: oppCh ? "LOCKED" : (oppRemSa.length <= 1 ? "PINCHED" : (oppRemSa.length === 2 ? "THIN" : "DEEP")),
        top_threats: oppRemSa.slice(0, 2).map(p => ({ id: p.id, name: CHAMP_BY_ID[p.id].name, icon: CHAMP_BY_ID[p.id].icon }))
      });
    });

    // Live Whole Line (AI Suggestion)
    const c9OwnBans = c9SideUp === "BLUE" ? blueBans : redBans;
    const chosenLineupIds = new Set(c9PicksList);
    const wholeByRole = {};
    ROLES.forEach(role => {
      if (c9RoleAssign[role]) {
        const cid = c9RoleAssign[role];
        const ch = CHAMP_BY_ID[cid];
        wholeByRole[role] = {
          role, player: c9Pools[role].player, id: cid, name: ch.name, icon: ch.icon,
          wr_pct: Math.round((c9ComfortLookup[cid]?.wr || 0.52) * 100),
          locked: true, tag: "LOCKED", reason: "Locked in current match", score: 999
        };
      }
    });
    ROLES.filter(r => !wholeByRole[r]).forEach(role => {
      const cands = pickCandidates.filter(c => c.role === role && !chosenLineupIds.has(c.id));
      const pick = cands[0] || CHAMPIONS.filter(c => c.roles.includes(role) && !c9Unavailable.has(c.id) && !chosenLineupIds.has(c.id)).map(c => ({
        id: c.id, name: c.name, role, player: c9Pools[role].player, icon: c.icon, wr_pct: 51, badge: "51% WR", bullets: ["", "Pro comfort"], score: 50
      }))[0];
      if (pick) {
        chosenLineupIds.add(pick.id);
        wholeByRole[role] = {
          role, player: c9Pools[role].player, id: pick.id, name: pick.name, icon: pick.icon,
          wr_pct: pick.wr_pct, locked: false, tag: pick.badge, reason: pick.bullets[1] || "Comfort pick", score: pick.score
        };
      }
    });
    const orderedLineup = ROLES.map(r => wholeByRole[r]).filter(Boolean);

    const wholeBanLine = [];
    const usedBans = new Set();
    c9OwnBans.slice(0, 5).forEach(cid => {
      if (CHAMP_BY_ID[cid]) {
        wholeBanLine.push({ id: cid, name: CHAMP_BY_ID[cid].name, role: CHAMP_BY_ID[cid].roles[0], icon: CHAMP_BY_ID[cid].icon, wr_pct: 52, locked: true, reason: "Banned" });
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
      for (const c of CHAMPIONS) {
        if (wholeBanLine.length >= 5) break;
        if (!oppUnavailable.has(c.id) && !chosenLineupIds.has(c.id) && !usedBans.has(c.id)) {
          const gPct = Math.round((c.global_wr || 0.52) * 100);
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
          nextMove = { action: "BAN", id: nb.id, name: nb.name, role: nb.role, icon: nb.icon };
        }
      } else {
        const np = orderedLineup.filter(s => !s.locked).sort((a, b) => b.score - a.score)[0];
        if (np) {
          np.is_next_turn = true;
          nextMove = { action: "PICK", id: np.id, name: np.name, role: np.role, player: np.player, icon: np.icon };
        }
      }
    }

    const avgLineWr = orderedLineup.reduce((s, x) => s + x.wr_pct, 0) / Math.max(1, orderedLineup.length);
    const fullLineWr = Math.min(76, Math.max(51, Math.round(avgLineWr * 0.65 + 24)));
    const liveWholeLine = {
      full_line_wr: fullLineWr,
      comp_traits: ["Frontline Engage Ready", "Balanced AP + AD Damage"],
      lineup: orderedLineup,
      bans: wholeBanLine,
      next_move: nextMove
    };

    let topCards = (turnInfo.action === "BAN"
      ? banCandidates.filter(b => !chosenLineupIds.has(b.id))
      : topPicks
    ).slice(0, 3);
    if (turnInfo.actor === "C9" && nextMove) {
      const pool = turnInfo.action === "BAN" ? banCandidates : pickCandidates;
      let matched = pool.find(c => c.id === nextMove.id);
      if (!matched && CHAMP_BY_ID[nextMove.id]) {
        const nCh = CHAMP_BY_ID[nextMove.id];
        const nWr = Math.round((nCh.global_wr || 0.52) * 100);
        matched = {
          id: nextMove.id, name: nCh.name, role: nextMove.role, player: nextMove.player || oppName,
          wr_pct: nWr, wr_swing: 4, icon: nCh.icon, splash: nCh.splash,
          badge: turnInfo.action === "BAN" ? `${nWr}% META WR` : `${nWr}% WR`,
          score: nWr, bullets: [`${nWr}% Pro Meta Win Rate`, "Synced with AI Suggestion plan"]
        };
      }
      if (matched) topCards = [matched].concat(topCards.filter(c => c.id !== matched.id)).slice(0, 3);
    } else if (turnInfo.actor === "OPPONENT" && opponentAiMove && CHAMP_BY_ID[opponentAiMove.champ_id]) {
      const oCh = CHAMP_BY_ID[opponentAiMove.champ_id];
      const oWr = Math.round((oCh.global_wr || 0.52) * 100);
      const oppCard = {
        id: opponentAiMove.champ_id, name: opponentAiMove.name, role: opponentAiMove.role,
        player: oppName, actor: "OPPONENT", wr_pct: oWr, wr_swing: 4,
        icon: oCh.icon, splash: oCh.splash, badge: `EXPECTED OPP ${opponentAiMove.action}`,
        score: oWr, bullets: [opponentAiMove.reason, `Expected ${oppName} ${opponentAiMove.action.toLowerCase()}`]
      };
      topCards = [oppCard].concat(topCards.filter(c => c.id !== oppCard.id)).slice(0, 3);
    }

    const currentGameNum = trimmedPrev.length + 1;
    const seriesRoadmap = buildSeriesRoadmap(
      totalMatches, trimmedPrev, currentGameNum, c9Pools, oppPools, isSoft,
      liveWholeLine, oppPicksList, inGameUsed
    );

    const postSummary = turnInfo.complete ? [
      `Projected Match Win Rate: Cloud9 Kia ${projectedC9Wr}% vs ${oppName} ${100 - projectedC9Wr}%.`,
      currentGameNum < totalMatches
        ? `Next ${totalMatches === 3 ? "BO3" : "BO5"} Step: Advance to Match ${currentGameNum + 1} (+${isSoft ? 5 : 10} new Fearless locks).`
        : `${totalMatches === 3 ? "BO3" : "BO5"} Decider Ready: Print stage card for final coach walkout.`
    ] : [];

    const c9PickSet = new Set(c9PicksList);
    const oppPickSet = new Set(oppPicksList);
    const banSet = new Set(allBans);
    const fearlessSet = new Set(fearlessLockedIds);

    return {
      data_source: "standalone_web_demo",
      fearless_mode: isSoft ? "SOFT" : "HARD",
      c9_locked_count: c9FearlessSet.size,
      opp_locked_count: oppFearlessSet.size,
      series_format: totalMatches === 3 ? "BO3" : "BO5",
      total_matches: totalMatches,
      opponent_name: oppName,
      game_number: currentGameNum,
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
      post_summary: postSummary,
      available_champions: CHAMPIONS.map(c => ({
        id: c.id, name: c.name, roles: c.roles, wr_pct: 51, icon: c.icon,
        locked_fearless: fearlessSet.has(c.id),
        locked_by_game: activeLockedMap[c.id] || null,
        status: fearlessSet.has(c.id) ? "FEARLESS_LOCKED" : (banSet.has(c.id) ? "BANNED" : (c9PickSet.has(c.id) ? "PICKED_C9" : (oppPickSet.has(c.id) ? "PICKED_OPP" : "AVAILABLE"))),
        unavailable: unavailable.has(c.id)
      }))
    };
  }

  function simulateSingleMatch(opponentId, previousGames, c9Side, startingActions, seriesFormat, fearlessMode) {
    let actions = (startingActions || []).filter(a => a && a.champ_id).map(a => ({
      side: String(a.side || "BLUE").toUpperCase(),
      action: String(a.action || "BAN").toUpperCase(),
      champ_id: String(a.champ_id)
    }));
    if (actions.length >= 20) actions = [];
    while (actions.length < 20) {
      const st = analyzeDraft({ opponent_id: opponentId, previous_games: previousGames, c9_side: c9Side, draft_actions: actions, series_format: seriesFormat, fearless_mode: fearlessMode });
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
    const finalSt = analyzeDraft({ opponent_id: opponentId, previous_games: previousGames, c9_side: c9Side, draft_actions: actions, series_format: seriesFormat, fearless_mode: fearlessMode });
    return {
      game_number: finalSt.game_number,
      c9_side: finalSt.c9_side,
      fearless_locked_count: finalSt.fearless_locked_count,
      c9_locked_count: finalSt.c9_locked_count,
      opp_locked_count: finalSt.opp_locked_count,
      projected_c9_wr: finalSt.projected_c9_wr,
      wr_delta: finalSt.wr_delta,
      draft_actions: actions,
      previous_games_before: (previousGames || []).slice(),
      history_entry: {
        game: finalSt.game_number,
        c9_picks: finalSt.c9_slots.map(s => s.champ_id).filter(Boolean),
        opp_picks: finalSt.opp_slots.map(s => s.champ_id).filter(Boolean),
        bans: finalSt.blue_bans.concat(finalSt.red_bans).map(b => b.id)
      },
      final_state: finalSt
    };
  }

  function autoSimulateScope(body) {
    const scope = ["CURRENT", "BO3", "BO5"].includes(String(body.scope || "").toUpperCase()) ? String(body.scope).toUpperCase() : "CURRENT";
    const mode = String(body.fearless_mode || "HARD").toUpperCase() === "SOFT" ? "SOFT" : "HARD";
    const side = String(body.c9_side || "BLUE").toUpperCase() === "RED" ? "RED" : "BLUE";
    const matches = [];
    if (scope === "CURRENT") {
      const fmt = String(body.series_format || "BO5").toUpperCase() === "BO3" ? "BO3" : "BO5";
      const prev = (body.previous_games || []).slice(0, fmt === "BO3" ? 2 : 4);
      matches.push(simulateSingleMatch(body.opponent_id, prev, side, body.draft_actions, fmt, mode));
    } else {
      const total = scope === "BO3" ? 3 : 5;
      let prev = [];
      for (let i = 0; i < total; i++) {
        const m = simulateSingleMatch(body.opponent_id, prev, side, [], scope, mode);
        matches.push(m);
        prev = prev.concat([m.history_entry]);
      }
    }
    return {
      scope,
      series_format: scope === "CURRENT" ? (String(body.series_format || "BO5").toUpperCase() === "BO3" ? "BO3" : "BO5") : scope,
      fearless_mode: mode,
      c9_side: side,
      opponent_name: matches[matches.length - 1].final_state.opponent_name,
      matches_simulated: matches.length,
      total_turns_simulated: matches.reduce((s, m) => s + m.draft_actions.length, 0),
      matches,
      final_state: matches[matches.length - 1].final_state
    };
  }

  function handle(url, options) {
    const u = new URL(url, "http://localhost");
    const path = u.pathname;
    const body = options && options.body ? JSON.parse(options.body) : {};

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
      const oppId = u.searchParams.get("opponent") || "tl_lta";
      const prof = OPPONENT_PROFILES[oppId] || OPPONENT_PROFILES.tl_lta;
      return {
        source: "standalone_web_demo",
        opponent_id: prof.id,
        opponent_name: prof.name,
        matches_analyzed: prof.matches_analyzed,
        telemetry_games: prof.matches_analyzed,
        headline_bullets: [
          { label: "Early Map", detail: "Prioritizes early top Voidgrubs over 1st Drake." },
          { label: "Draft Focus", detail: "Targets comfort engage Supports and Top tanks early." },
          { label: "Mid-Game", detail: "Forces river objective fights at 20:00." },
          { label: "Bo5 Stamina", detail: "Sharp drop-off in Games 4–5 under Fearless locks." }
        ]
      };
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
