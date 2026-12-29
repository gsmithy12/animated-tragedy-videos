import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_dump, SH.s_twist, SH.s_creep, SH.s_gas, SH.s_impact, SH.s_deep,
         SH.s_cost, SH.s_bought, SH.s_years]
BOUNDS = [0, 2.24, 4.62, 6.6, 8.59, 12.13, 13.59, 17.37, 20.44, 22.50, 26.23, 31.47, 34.69, 37.37]
CAPS = [(0.0, "They burned the town dump"), (1.15, "to clean it."), (2.40, "It never went out."),
        (3.72, "Over a thousand people"), (4.85, "lived on top."),
        (6.21, "The dump sat"), (7.05, "in an old mine pit."),
        (8.81, "The real fuel wasn't rubbish."), (11.27, "It was coal, under the town."),
        (12.39, "The fire crept in."),
        (13.82, "Deadly gas seeped indoors."), (15.97, "Roads split."),
        (17.59, "A backyard caved"), (18.70, "into a smoking pit..."), (20.78, "150 feet deep."),
        (22.73, "Putting it out?"), (23.69, "$663 million."),
        (26.45, "They moved the town instead."),
        (28.85, "545 properties,"), (30.25, "bought out."),
        (31.69, "It could burn for up to"), (32.95, "250 years."),
        (34.91, "This is the road it tore apart.")]
HILITE = {"never", "thousand", "coal", "coal,", "crept", "gas", "split.", "split", "150", "$663", "663", "545", "250"}
PLACE = "CENTRALIA, PENNSYLVANIA, USA · 1962"
BANNER = "CENTRALIA MINE FIRE · 1962"
HOOK = ["IT NEVER", "WENT OUT"]

ATMOS = {"default": "mist", 0: ["embers", "mist"], 2: "motes", 3: ["embers", ("firelight", {"y": 1240})], 4: "embers",
         5: ["embers", "mist"], 6: "mist", 7: "ash", 8: ["embers", "mist"], 9: "embers", 10: "ash", 11: ["ash", "mist"]}
LOOK = "noir"
MUSIC = "dread"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_CAVE, 1.0), (S["s_hook"] + SH.T_HOOK, 0.6), (S["s_gas"] + SH.T_SPLIT, 0.5)]
WHIPS = {3: 1, 6: -1, 10: 1}

PHOTO = dict(path="/home/claude/animated-tragedy-videos/photos/centralia-mine-fire.jpg",
             caption="Steam rising from the cracked Route 61 above the Centralia mine fire, autumn 2000",
             credit="Photo: James St. John / Wikimedia Commons / CC BY 2.0",
             lines=("Burning underground", "since 1962", "and still burning"),
             date_line="Centralia, Pennsylvania · fire began May 1962")
COVER = dict(title="IT NEVER WENT OUT", kicker="CENTRALIA MINE FIRE · 1962", stat="BURNING SINCE 1962", shot="s_impact", at=0.75)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("night", S["s_stakes"]), 0.0, gain=0.12)
    bus.bed(A.ambience("wind", S["s_creep"] - S["s_stakes"]), S["s_stakes"], gain=0.12)
    bus.bed(A.ambience("underground", DD["s_creep"]), S["s_creep"], gain=0.15)
    bus.bed(A.ambience("night", DD["s_gas"]), S["s_gas"], gain=0.12)
    bus.bed(A.ambience("wind", S["s_photo"] - S["s_impact"] + 3.0), S["s_impact"], gain=0.12)
    # hook: fire in the seams, the road splits, steam
    bus.add(A.fire(DD["s_hook"], 0.5), 0.0, gain=0.3, pan=-0.2)
    bus.add(A.rubble(1.2), SH.T_HOOK, gain=0.6)
    bus.add(A.impact("concrete", 0.7), SH.T_HOOK, gain=0.6)
    bus.add(A.steam(1.4), SH.T_HOOK + 0.2, gain=0.4, pan=0.2)
    # stakes: the counter, a street
    bus.add(A.counter_ticks(1.0, 20), S["s_stakes"] + 0.1, gain=0.45, pan=0.3)
    bus.add(A.crowd(DD["s_stakes"], "murmur"), S["s_stakes"], gain=0.2)
    bus.add(A.footsteps(1.5, 1.8, "hard"), S["s_stakes"] + 0.3, gain=0.2, pan=-0.3)
    # dump: the rubbish burning
    bus.add(A.fire(DD["s_dump"], 1.0), S["s_dump"], gain=0.5)
    bus.add(A.wood_crack(), S["s_dump"] + 0.7, gain=0.35, pan=0.3)
    bus.add(A.pop(), S["s_dump"] + 0.4, gain=0.3, pan=0.2)
    # twist: the reveal
    bus.add(A.hit(), S["s_twist"] + 0.15, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.electric(0.6), S["s_twist"] + 0.15, gain=0.3)
    bus.add(A.pop(), S["s_twist"] + 1.2, gain=0.3, pan=-0.3)
    bus.add(A.pop(), S["s_twist"] + 2.5, gain=0.3, pan=0.3)
    # creep: fire crawling through the tunnels
    bus.add(A.fire(DD["s_creep"], 0.8), S["s_creep"], gain=0.5, pan=-0.3)
    bus.add(A.creak(0.8, "wood"), S["s_creep"] + 0.4, gain=0.35, pan=0.3)
    # gas + road
    bus.add(A.gas_hiss(DD["s_gas"]), S["s_gas"], gain=0.35, pan=-0.2)
    bus.add(A.heartbeat(2.2, 70, 90), S["s_gas"], gain=0.25)
    bus.add(A.impact("concrete", 0.8), S["s_gas"] + SH.T_SPLIT, gain=0.6, pan=0.1)
    bus.add(A.steam(1.2), S["s_gas"] + SH.T_SPLIT + 0.1, gain=0.35, pan=0.3)
    # impact: the backyard caves in
    bus.add(A.creak(0.8, "wood"), S["s_impact"] + 0.3, gain=0.3, pan=-0.2)
    bus.add(A.collapse(1.8, 1.0), S["s_impact"] + SH.T_CAVE, gain=0.9)
    bus.add(A.sub_drop(), S["s_impact"] + SH.T_CAVE, gain=0.5)
    bus.add(A.steam(1.6), S["s_impact"] + SH.T_CAVE + 0.3, gain=0.4)
    # deep: the counter, the hole hissing
    bus.add(A.counter_ticks(1.0, 15), S["s_deep"] + 0.3, gain=0.45, pan=-0.3)
    bus.add(A.steam(DD["s_deep"]), S["s_deep"], gain=0.3, pan=0.1)
    bus.add(A.fire(DD["s_deep"], 0.6), S["s_deep"], gain=0.3)
    # cost: drills and the counter
    bus.add(A.engine(DD["s_cost"], 0.9), S["s_cost"], gain=0.3, pan=0.2)
    bus.add(A.counter_ticks(1.2, 22), S["s_cost"] + 1.2, gain=0.45)
    bus.add(A.hit(), S["s_cost"] + 2.4, gain=0.4)
    # bought: houses come down, footsteps
    for k in range(7):
        bus.add(A.rubble(0.9), S["s_bought"] + 0.5 + k * (DD["s_bought"] - 1.2) / 7, gain=0.4, pan=-0.6 + k * 0.2)
    bus.add(A.footsteps(DD["s_bought"], 1.8, "hard"), S["s_bought"], gain=0.25, pan=0.2)
    bus.add(A.counter_ticks(1.6, 24), S["s_bought"] + 2.6, gain=0.45)
    # years: wind over the empty town, steam vents
    bus.add(A.steam(DD["s_years"]), S["s_years"], gain=0.3, pan=0.4)
    bus.add(A.counter_ticks(1.2, 18), S["s_years"] + 1.3, gain=0.45, pan=0.3)
    bus.add(A.creak(0.6, "metal"), S["s_years"] + 0.5, gain=0.25, pan=-0.3)
