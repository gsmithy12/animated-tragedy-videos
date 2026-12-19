import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_stakes, SH.s_tip, SH.s_sink, SH.s_impact, SH.s_school, SH.s_toll, SH.s_twist, SH.s_xray]
BOUNDS = [0, 3.57, 8.30, 13.48, 16.35, 22.66, 24.37, 28.78, 30.77, 35.52, 38.30]
CAPS = [(0.0, "A black wave of coal waste"), (1.75, "swallowed a village school."),
        (3.80, "Aberfan, Wales, 1966."), (6.40, "Lessons had just begun."),
        (8.54, "Above the village"), (9.60, "towered Tip Seven."),
        (10.96, "111 feet"), (11.90, "of mining waste."),
        (13.70, "Overnight, its peak"), (14.90, "sank nine feet."),
        (16.59, "At 9:15,"), (17.50, "it broke loose..."),
        (19.19, "140,000 cubic yards"), (21.00, "slid downhill."),
        (22.89, "It buried the school."),
        (24.61, "144 people died."), (26.79, "116 were children."),
        (29.01, "But rain alone didn't do it."),
        (31.00, "The Coal Board dumped it on springs"), (33.10, "marked on maps since 1874."),
        (35.75, "This is where the school stood...")]
HILITE = {"111", "nine", "9:15,", "140,000", "144", "116", "springs", "1874.", "buried", "school.", "loose..."}
PLACE = "ABERFAN, WALES · 1966"
BANNER = "ABERFAN · 1966"
HOOK = ["A BLACK WAVE", "HIT A SCHOOL"]

LOOK = "ink"
MUSIC = "brutal"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_BREAK, 1.0), (S["s_hook"] + SH.T_HOOK_HIT, 0.6),
                         (S["s_school"] + SH.T_SCH, 0.75), (S["s_sink"] + SH.T_SLUMP + 0.3, 0.3)]
WHIPS = {2: 1, 4: -1, 8: 1}

PHOTO = dict(path="photos/aberfan.jpg",
             caption="The Aberfan Memorial Garden, on the site of Pantglas Junior School",
             credit="Photo: Stephen McKay / Geograph / CC BY-SA 2.0",
             lines=("In memory of", "the 144 people", "who lost their lives"),
             date_line="Aberfan, Wales · 21 October 1966")
COVER = dict(title="IT BURIED A SCHOOL", kicker="ABERFAN · 1966", stat="144 DEAD", shot="s_hook", at=0.33)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("rain", S["s_toll"]), 0.0, gain=0.12)
    bus.bed(A.ambience("room", DD["s_toll"]), S["s_toll"], gain=0.12)
    bus.bed(A.ambience("rain", S["s_photo"] - S["s_twist"]), S["s_twist"], gain=0.14)
    # hook: the roar of the slide reaching the school
    bus.add(A.water_rush(3.4, 1.0), 0.0, gain=0.6, pan=-0.3)
    bus.add(A.rubble(2.0), SH.T_HOOK_HIT, gain=0.7)
    bus.add(A.collapse(2.0, 0.9), SH.T_HOOK_HIT, gain=0.7, pan=0.1)
    # stakes: the school bell, footsteps on the wet street
    bus.add(A.alarm(1.2, "bell"), S["s_stakes"] + 0.4, gain=0.25, pan=0.3, dist=0.5)
    bus.add(A.footsteps(4.6, 2.0, "hard"), S["s_stakes"] + 0.0, gain=0.4, pan=-0.3)
    bus.add(A.pop(), S["s_stakes"] + 2.6, gain=0.3)
    # tip: the tram rumbling up and tipping, the counter
    bus.add(A.engine(4.5, 0.6), S["s_tip"] + 0.0, gain=0.25, pan=0.5)
    bus.add(A.rubble(1.0), S["s_tip"] + 1.6, gain=0.35, pan=0.1)
    bus.add(A.counter_ticks(1.6, 22), S["s_tip"] + 2.5, gain=0.4, pan=0.2)
    bus.add(A.rubble(1.0), S["s_tip"] + 3.8, gain=0.3, pan=0.1)
    # sink: the crown slumps
    bus.add(A.collapse(1.4, 0.5), S["s_sink"] + SH.T_SLUMP, gain=0.5)
    bus.add(A.counter_ticks(1.1, 9), S["s_sink"] + SH.T_SLUMP, gain=0.4, pan=0.2)
    bus.add(A.stamp(), S["s_sink"] + 1.7, gain=0.4)
    # impact: the tip breaks loose
    bus.add(A.hit(), S["s_impact"] + 0.1, gain=0.4)
    bus.add(A.impact("concrete", 1.0), S["s_impact"] + SH.T_BREAK, gain=0.9)
    bus.add(A.collapse(3.0, 1.0), S["s_impact"] + SH.T_BREAK + 0.05, gain=0.8)
    bus.add(A.water_rush(4.0, 1.0), S["s_impact"] + SH.T_BREAK + 0.2, gain=0.6, pan=0.3)
    bus.add(A.counter_ticks(1.8, 26), S["s_impact"] + 2.85, gain=0.4, pan=0.2)
    # school
    bus.add(A.water_rush(1.7, 1.0), S["s_school"] + 0.0, gain=0.6, pan=-0.4)
    bus.add(A.impact("concrete", 0.9), S["s_school"] + SH.T_SCH, gain=0.85)
    bus.add(A.rubble(1.4), S["s_school"] + SH.T_SCH + 0.1, gain=0.6)
    bus.add(A.crowd(1.2, "gasp"), S["s_school"] + SH.T_SCH + 0.2, gain=0.3, pan=0.6)
    # toll: the silent classroom
    bus.add(A.clock(4.4, 60), S["s_toll"] + 0.0, gain=0.25, pan=0.4)
    bus.add(A.counter_ticks(1.2, 18), S["s_toll"] + 0.2, gain=0.35, pan=0.2)
    bus.add(A.counter_ticks(1.0, 14), S["s_toll"] + 2.45, gain=0.35, pan=0.2)
    bus.add(A.drip(), S["s_toll"] + 1.6, gain=0.3, pan=-0.5)
    # twist
    bus.add(A.wind(2.0, 0.8), S["s_twist"] + 0.0, gain=0.3, pan=0.4)
    bus.add(A.hit(), S["s_twist"] + SH.T_TW + 0.4, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + SH.T_TW + 0.5, gain=0.6)
    # x-ray: the scan, water rising, the callouts
    bus.add(A.whoosh("riser"), S["s_xray"] + 0.0, gain=0.4)
    bus.add(A.water_rush(3.0, 0.4), S["s_xray"] + 0.6, gain=0.35, pan=-0.2)
    bus.add(A.bubbles(2.0), S["s_xray"] + 1.0, gain=0.3)
    for k, dt in enumerate((0.9, 2.0)):
        bus.add(A.pop(), S["s_xray"] + dt, gain=0.35, pan=(0.3, -0.3)[k])
    bus.add(A.stamp(), S["s_xray"] + 2.7, gain=0.55)
