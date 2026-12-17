import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_flee, SH.s_found, SH.s_theories, SH.s_twist, SH.s_slab, SH.s_cold]
BOUNDS = [0, 3.14, 6.27, 12.30, 15.63, 21.17, 25.82, 29.43, 32.52, 34.35, 37.51]
CAPS = [(0.0, "They cut their tent open from the inside..."), (2.39, "and ran."),
        (3.37, "Ural Mountains,"), (4.54, "February 1959."),
        (6.50, "Nine experienced hikers."), (8.53, "Down to minus thirty degrees."),
        (10.51, "Some in socks. Some barefoot."),
        (12.53, "They fled more than a kilometre downhill,"), (14.81, "in the dark."),
        (15.86, "Searchers found the tent weeks later."), (18.10, "Empty."),
        (18.96, "The last four weren't found until May."),
        (21.40, "For sixty years,"), (22.74, "people blamed aliens, yetis, secret weapons."),
        (26.06, "But scientists now think the real cause was"), (28.67, "snow."),
        (29.66, "A small slab slid onto the tent in the night..."),
        (32.87, "Then the cold did the rest."),
        (34.58, "This is their tent,"), (35.79, "as the searchers found it...")]
HILITE = {"inside...", "nine", "thirty", "kilometre", "empty.", "may.", "snow.", "slab", "cold"}
BANNER = "DYATLOV PASS · 1959"
HOOK = ["CUT OPEN", "FROM INSIDE"]

LOOK = "ink"
MUSIC = "horror"

IMPACTS = []
T_HIT = 1.9
CAM_IMPACTS = lambda S: [(S["s_slab"] + T_HIT, 1.0), (S["s_found"] + 2.4, 0.3)]
WHIPS = {2: 1, 5: -1, 8: 1}

PHOTO = dict(path="dyatlov-tent.jpg",
             caption="The hikers' tent as searchers found it, cut open from the inside, 26 February 1959",
             credit="Photo: Soviet investigators, 1959 / Wikimedia Commons / public domain",
             lines=("In memory of", "the nine hikers", "who lost their lives"),
             date_line="Kholat Syakhl, northern Urals · February 1959")
COVER = dict(title="WHY DID THEY RUN?", kicker="DYATLOV PASS · 1959", stat="9 DEAD", shot="s_hook", at=0.75)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("wind", S["s_photo"]), 0.0, gain=0.14)
    # hook: torn canvas, feet in snow
    bus.add(A.creak(0.5, "wood"), 0.05, gain=0.5, pan=-0.1)
    bus.add(A.footsteps(2.8, 3.2, "gravel"), 0.2, gain=0.55, pan=0.2)
    bus.add(A.wind(3.0, 0.8), 0.0, gain=0.35)
    # map
    bus.add(A.whoosh("deep"), S["s_map"] + 0.2, gain=0.5)
    bus.add(A.hit(), S["s_map"] + 2.0, gain=0.4)
    # stakes
    bus.add(A.counter_ticks(0.8, 9), S["s_stakes"] + 0.1, gain=0.45, pan=-0.3)
    bus.add(A.counter_ticks(1.2, 30), S["s_stakes"] + 2.2, gain=0.4, pan=0.4)
    bus.add(A.wind(4.0, 1.0), S["s_stakes"] + 1.5, gain=0.4)
    bus.add(A.hit(), S["s_stakes"] + DD["s_stakes"] - 1.5, gain=0.35)
    # flee
    bus.add(A.footsteps(3.2, 3.4, "gravel"), S["s_flee"] + 0.0, gain=0.6, pan=0.1)
    bus.add(A.breath(), S["s_flee"] + 0.8, gain=0.35, pan=-0.2)
    bus.add(A.wind(3.0, 0.9), S["s_flee"] + 0.3, gain=0.35)
    # found
    bus.add(A.footsteps(1.0, 2.0, "gravel"), S["s_found"] + 0.0, gain=0.5)
    bus.add(A.hit(), S["s_found"] + 2.4, gain=0.45)
    bus.add(A.whoosh("swish"), S["s_found"] + 3.0, gain=0.35)
    # theories
    for k, dt in enumerate((1.9, 2.5, 3.0)):
        bus.add(A.hit(), S["s_theories"] + dt, gain=0.4, pan=(-0.3, 0.0, 0.3)[k])
    bus.add(A.whoosh("swish"), S["s_theories"] + DD["s_theories"] - 0.6, gain=0.4)
    # twist
    bus.add(A.whoosh("riser"), S["s_twist"] + 0.0, gain=0.45)
    bus.add(A.wind(2.5, 1.0), S["s_twist"] + 0.6, gain=0.35, pan=-0.4)
    bus.add(A.sub_drop(), S["s_twist"] + 2.85, gain=0.8)
    # slab
    bus.add(A.rubble(1.8), S["s_slab"] + 0.1, gain=0.45, pan=-0.4)
    bus.add(A.impact("concrete", 0.9), S["s_slab"] + T_HIT, gain=0.9)
    bus.add(A.collapse(1.2, 0.6), S["s_slab"] + T_HIT + 0.05, gain=0.5)
    # cold
    bus.add(A.fire(1.8, 0.4), S["s_cold"] + 0.0, gain=0.35, pan=-0.3)
    bus.add(A.heartbeat(1.8, 60, 40), S["s_cold"] + 0.0, gain=0.4)
    bus.add(A.wind(2.5, 1.0), S["s_cold"] + 0.4, gain=0.45)
