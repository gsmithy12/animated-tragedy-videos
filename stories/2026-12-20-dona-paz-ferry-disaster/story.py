import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_packed, SH.s_impact, SH.s_spread, SH.s_jackets, SH.s_sink, SH.s_twist, SH.s_toll]
BOUNDS = [0, 1.65, 3.90, 5.56, 12.80, 18.56, 20.81, 23.36, 26.18, 31.07, 35.18, 37.80]
CAPS = [(0.0, "The sea itself was on fire."), (2.03, "A ferry packed with families,"), (3.94, "sailing home for Christmas."),
        (5.79, "It was licensed for 1,518 passengers."), (9.35, "Survivors say over 4,000"), (11.35, "were aboard."),
        (13.02, "At night, it hit a fuel tanker."), (15.06, "8,800 barrels of fuel..."), (18.03, "ignited."),
        (18.79, "Burning oil spread across the water."), (21.04, "Survivors found no life jackets."),
        (23.58, "Within 2 hours, the ferry was gone."), (26.40, "But the real killer wasn't the fire."),
        (28.61, "It was the tickets,"), (29.78, "sold off the books."), (31.28, "More than 4,000 died."),
        (33.70, "24 survived."), (35.41, "This is the ship, before that night.")]
HILITE = {"fire", "christmas", "1,518", "4,000", "tanker", "8,800", "ignited", "jackets", "2", "tickets", "24", "books"}
BANNER = "THE DOÑA PAZ · 1987"
HOOK = ["THE SEA", "WAS ON FIRE"]

LOOK = "clean"
MUSIC = "brutal"

IMPACTS = [(18.03, 0.55)]
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_IGN, 1.0), (S["s_impact"] + SH.T_HIT, 0.6)]
WHIPS = {2: 1, 6: -1, 8: 1}

PHOTO = dict(path="photos/dona-paz.jpg",
             caption="The Doña Paz docked at Tacloban, Leyte",
             credit="Photo: lindsaybridge / Wikimedia Commons / CC BY-SA 2.0",
             lines=("In memory of", "more than 4,000 people", "who lost their lives"),
             date_line="Tablas Strait, Philippines · 20 December 1987")
COVER = dict(title="THE SEA WAS ON FIRE", kicker="DOÑA PAZ · 1987", stat="4,000+ DEAD", shot="s_hook", at=0.5)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("sea", S["s_photo"]), 0.0, gain=0.13)
    bus.bed(A.ambience("fire", DD["s_hook"]), 0.0, gain=0.10)
    bus.bed(A.ambience("fire", S["s_photo"] - S["s_spread"]), S["s_spread"], gain=0.09)
    # hook: roaring fire on the water, creaking hull
    bus.add(A.fire(1.6, 1.0), 0.0, gain=0.6)
    bus.add(A.metal_groan(1.4, 0.8), 0.2, gain=0.4, pan=0.2)
    # map
    bus.add(A.whoosh("deep"), S["s_map"] + 0.1, gain=0.45)
    bus.add(A.hit(), S["s_map"] + 1.5, gain=0.35)
    # stakes: the ship's engine, bow wave, a cheerful crowd
    bus.add(A.engine(1.7, 0.7), S["s_stakes"], gain=0.35)
    bus.add(A.splash(0.4), S["s_stakes"] + 0.4, gain=0.3, pan=0.5)
    bus.add(A.crowd(1.7, "murmur"), S["s_stakes"], gain=0.3, pan=-0.3)
    # packed: crowded deck, the counter, the gauge into the red
    bus.add(A.crowd(7.0, "murmur"), S["s_packed"], gain=0.4, pan=-0.2)
    bus.add(A.engine(7.0, 0.6), S["s_packed"], gain=0.2)
    bus.add(A.counter_ticks(1.2, 18), S["s_packed"] + 1.5, gain=0.4, pan=0.2)
    bus.add(A.counter_ticks(1.2, 22), S["s_packed"] + 3.8, gain=0.45, pan=0.2)
    bus.add(A.hit(), S["s_packed"] + 5.0, gain=0.3)
    # impact: engines, the crash, the counter, the fuel ignites
    bus.add(A.engine(1.6, 1.0), S["s_impact"], gain=0.35, pan=0.3)
    bus.add(A.impact("metal", 1.0), S["s_impact"] + SH.T_HIT, gain=0.85)
    bus.add(A.metal_groan(1.6, 0.9), S["s_impact"] + SH.T_HIT + 0.1, gain=0.5, pan=0.3)
    bus.add(A.counter_ticks(1.2, 22), S["s_impact"] + 2.3, gain=0.4, pan=-0.2)
    bus.add(A.explosion(1.6), S["s_impact"] + SH.T_IGN, gain=1.0)
    # spread: fire roars across the water, the fire, a gasp, the hull
    bus.add(A.fire(2.3, 1.2), S["s_spread"], gain=0.6)
    bus.add(A.crowd(2.0, "gasp"), S["s_spread"] + 0.3, gain=0.3, pan=-0.4)
    bus.add(A.metal_groan(1.6, 0.7), S["s_spread"] + 0.6, gain=0.4, pan=0.4)
    # jackets: the locker door creaks, the freeze stamp
    bus.add(A.creak(0.8, "metal"), S["s_jackets"] + 0.1, gain=0.5, pan=0.3)
    bus.add(A.fire(2.5, 0.6), S["s_jackets"], gain=0.35, pan=0.5)
    bus.add(A.stamp(), S["s_jackets"] + 1.0, gain=0.55)
    # sink: the hull groans, water rushes, bubbles
    bus.add(A.metal_groan(2.2, 0.7), S["s_sink"] + 0.1, gain=0.55)
    bus.add(A.water_rush(2.6, 0.8), S["s_sink"] + 0.4, gain=0.5, pan=-0.2)
    bus.add(A.bubbles(1.5), S["s_sink"] + 1.3, gain=0.4)
    bus.add(A.counter_ticks(0.25, 3), S["s_sink"] + 0.1, gain=0.4, pan=0.2)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.15, gain=0.7)
    bus.add(A.whoosh("riser"), S["s_twist"] + 0.3, gain=0.4)
    bus.add(A.sub_drop(), S["s_twist"] + 1.2, gain=0.6)
    for k, dt in enumerate((1.3, 1.8, 2.7)):
        bus.add(A.pop(), S["s_twist"] + dt, gain=0.35, pan=(-0.3, 0.3, 0.0)[k])
    bus.add(A.typewriter(10, 12), S["s_twist"] + 2.3, gain=0.3, pan=0.4)
    # toll: gentle waves, counters
    bus.add(A.wave_crash(0.5), S["s_toll"] + 0.2, gain=0.3, pan=-0.3)
    bus.add(A.counter_ticks(1.0, 16), S["s_toll"] + 0.15, gain=0.4, pan=0.2)
    bus.add(A.counter_ticks(0.6, 8), S["s_toll"] + 2.55, gain=0.4, pan=0.2)
    bus.add(A.hit(), S["s_toll"] + 3.2, gain=0.35)
