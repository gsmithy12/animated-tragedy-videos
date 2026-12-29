import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_fall, SH.s_stakes, SH.s_floor18, SH.s_match, SH.s_leak, SH.s_impact, SH.s_sag,
         SH.s_collapse, SH.s_twist, SH.s_xray, SH.s_paper]
BOUNDS = [0, 1.59, 4.17, 7.22, 9.16, 11.03, 13.26, 15.58, 18.91, 22.74, 25.04, 28.95, 33.89, 36.48]
CAPS = [(0.0, "The explosion was small."), (1.80, "A whole corner of the tower"), (2.95, "fell anyway."),
        (4.42, "22 floors,"), (5.40, "finished two months before."),
        (7.47, "At dawn, on floor 18,"), (9.30, "a woman struck a match for tea."),
        (11.29, "Gas had leaked all night."),
        (13.51, "The blast punched out one wall..."), (15.96, "and the floors above"), (16.61, "lost their support."),
        (19.17, "They dropped,"), (20.10, "smashing every floor below"), (21.40, "to the ground."),
        (23.00, "But the real killer wasn't the gas."),
        (25.30, "The tower was stacked concrete slabs,"), (27.79, "with no frame."),
        (29.20, "Years later,"), (30.19, "its joints were found packed"), (31.80, "with newspaper, not concrete."),
        (34.14, "This is what was left of that corner.")]
HILITE = {"small", "22", "18", "match", "leaked", "wall", "support", "dropped", "gas", "frame", "newspaper"}
PLACE = "CANNING TOWN, LONDON, UK · 1968"
BANNER = "RONAN POINT · 1968"
HOOK = ["A SMALL BLAST", "A CORNER FELL"]

ATMOS = {"default": "mist", 4: "motes", 5: "motes", 6: ["ash", "mist"], 7: ["ash", "mist"], 8: ["ash", "mist"], 9: "ash", 10: "motes", 11: "motes"}
LOOK = "clean"
MUSIC = "brutal"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_IMP, 1.0), (S["s_hook"] + SH.T_HOOK, 0.6),
                         (S["s_fall"] + 1.93, 0.5), (S["s_collapse"] + 1.75, 0.8), (S["s_twist"] + 0.1, 0.3)]
WHIPS = {3: 1, 9: -1, 11: 1}

PHOTO = dict(path="/home/claude/animated-tragedy-videos/photos/ronan-point.jpg",
             caption="Ronan Point after the collapse, Canning Town, 16 May 1968",
             credit="Photo: Derek Voller / Geograph / Wikimedia Commons / CC BY-SA 2.0",
             lines=("In memory of", "the people who died", "at Ronan Point"),
             date_line="Canning Town, London · 16 May 1968")
COVER = dict(title="A SMALL BLAST. A CORNER FELL.", kicker="RONAN POINT · 1968", stat="22 FLOORS", shot="s_fall", at=0.55)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("wind", S["s_match"]), 0.0, gain=0.13)
    bus.bed(A.ambience("room", DD["s_match"] + DD["s_leak"]), S["s_match"], gain=0.12)
    bus.bed(A.ambience("wind", S["s_paper"] - S["s_impact"]), S["s_impact"], gain=0.13)
    bus.bed(A.ambience("room", S["s_photo"] - S["s_paper"] + 3.0), S["s_paper"], gain=0.12)
    # hook: the small blast, then the corner gives way
    bus.add(A.explosion(0.6), SH.T_HOOK, gain=0.6, pan=-0.2)
    bus.add(A.rubble(1.6), SH.T_HOOK + 0.5, gain=0.6, pan=-0.2)
    bus.add(A.creak(0.6, "wood"), SH.T_HOOK + 0.3, gain=0.3, pan=-0.3)
    # fall: the corner hits the ground
    bus.add(A.rubble(2.0), S["s_fall"] + 0.2, gain=0.6, pan=-0.3)
    bus.add(A.impact("concrete", 1.0), S["s_fall"] + 1.93, gain=0.8, pan=-0.2)
    bus.add(A.sub_drop(), S["s_fall"] + 1.93, gain=0.4)
    # stakes: the counter, the wind at dawn
    bus.add(A.counter_ticks(1.3, 22), S["s_stakes"] + 0.2, gain=0.45, pan=0.2)
    bus.add(A.wind(DD["s_stakes"], 0.4), S["s_stakes"], gain=0.2, pan=0.3)
    # floor 18: wind high up, a kettle-window glow
    bus.add(A.wind(DD["s_floor18"], 0.6), S["s_floor18"], gain=0.25, pan=-0.3)
    bus.add(A.pop(), S["s_floor18"] + 0.3, gain=0.3, pan=0.3)
    # match: footsteps, the strike, the flame
    bus.add(A.footsteps(0.6, 1.6, "hard"), S["s_match"], gain=0.3, pan=-0.2)
    bus.add(A.gas_hiss(DD["s_match"]), S["s_match"], gain=0.18, pan=0.3)
    bus.add(A.tick(0.6), S["s_match"] + SH.T_MATCH - 0.05, gain=0.5, pan=0.2)
    bus.add(A.fire(0.8, 0.3), S["s_match"] + SH.T_MATCH, gain=0.35, pan=0.2)
    # leak: the clock and the hiss
    bus.add(A.clock(DD["s_leak"], 120), S["s_leak"], gain=0.35, pan=-0.3)
    bus.add(A.gas_hiss(DD["s_leak"]), S["s_leak"], gain=0.35, pan=0.2)
    bus.add(A.drip(), S["s_leak"] + 0.6, gain=0.25, pan=0.4)
    # impact: the blast, the wall panel, the floors dropping
    bus.add(A.explosion(1.0), S["s_impact"] + SH.T_IMP, gain=1.0)
    bus.add(A.impact("concrete", 0.8), S["s_impact"] + SH.T_IMP + 0.3, gain=0.6, pan=-0.4)
    bus.add(A.rubble(2.5), S["s_impact"] + SH.T_IMP + 0.4, gain=0.7)
    # sag: the corner groans and starts to go
    bus.add(A.creak(1.4, "metal"), S["s_sag"] + 0.2, gain=0.45, pan=-0.3)
    bus.add(A.rubble(DD["s_sag"]), S["s_sag"] + 0.4, gain=0.5, pan=-0.2)
    bus.add(A.impact("concrete", 0.6), S["s_sag"] + 1.8, gain=0.5, pan=-0.3)
    # collapse: floor after floor, then the ground
    for k in range(4):
        bus.add(A.impact("concrete", 0.5), S["s_collapse"] + 0.2 + k * 0.35, gain=0.45, pan=-0.3)
    bus.add(A.rubble(2.5), S["s_collapse"] + 0.3, gain=0.7, pan=-0.2)
    bus.add(A.impact("concrete", 1.2), S["s_collapse"] + 1.75, gain=0.9)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.1, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.pop(), S["s_twist"] + 0.6, gain=0.35, pan=0.3)
    bus.add(A.pop(), S["s_twist"] + 1.2, gain=0.35, pan=0.3)
    # x-ray: the scan, the load running down the walls
    bus.add(A.electric(0.6), S["s_xray"] + 0.1, gain=0.35)
    bus.add(A.creak(1.2, "metal"), S["s_xray"] + 1.0, gain=0.3, pan=-0.3)
    bus.add(A.pop(), S["s_xray"] + 0.9, gain=0.3, pan=0.3)
    # newspaper: footsteps, rubble underfoot, the callout
    bus.add(A.footsteps(0.8, 1.6, "hard"), S["s_paper"], gain=0.3, pan=0.3)
    bus.add(A.rubble(0.8), S["s_paper"] + 0.5, gain=0.25, pan=-0.2)
    bus.add(A.pop(), S["s_paper"] + 0.4, gain=0.3, pan=-0.3)
