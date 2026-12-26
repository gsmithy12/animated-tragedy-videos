import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_fixes, SH.s_stakes, SH.s_climb, SH.s_impact, SH.s_return, SH.s_second, SH.s_twist,
         SH.s_pressure, SH.s_crack, SH.s_tank]
BOUNDS = [0, 2.40, 4.23, 7.59, 9.54, 12.55, 15.16, 20.60, 23.77, 27.01, 29.98, 34.00, 37.15]
CAPS = [(0.0, "They fixed every cause they could imagine."), (2.60, "They missed the real one."),
        (4.48, "35 people boarded"), (5.90, "the world's first jet airliner."),
        (7.84, "At 27,000 feet,"), (9.71, "it tore apart..."), (11.69, "in mid-air."),
        (12.80, "10 weeks later,"), (13.90, "the Comets flew again."),
        (15.41, "16 days after that,"), (17.08, "another broke up."), (18.46, "21 more lives."),
        (20.85, "The real killer was"), (22.00, "a tiny window in the roof."),
        (24.02, "Every flight,"), (25.12, "the cabin swelled with pressure."),
        (27.25, "Cracks crept from the rivet holes"), (28.60, "at its corner."),
        (30.23, "A test fuselage split"), (31.90, "after about 3,000 flights."),
        (34.25, "This is the piece of her roof"), (35.50, "they pulled from the sea.")]
HILITE = {"missed", "35", "27,000", "apart", "21", "window", "roof", "cracks", "rivet", "3,000", "16"}
PLACE = "OFF ELBA, ITALY · 1954"
BANNER = "THE COMET CRASHES · 1954"
HOOK = ["THEY MISSED", "THE REAL ONE"]

ATMOS = {"default": "mist", 1: "motes", 7: "motes", 10: "motes"}
LOOK = "ink"
MUSIC = "dread"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_IMP, 1.0), (S["s_hook"] + SH.T_HOOK, 0.7),
                         (S["s_second"] + SH.T_SEC, 0.8), (S["s_tank"] + SH.T_SPLIT, 0.5), (S["s_twist"] + 0.1, 0.3)]
WHIPS = {2: 1, 5: -1, 7: 1}

PHOTO = dict(path="photos/de-havilland-comet.jpg",
             caption="The torn piece of G-ALYP's roof recovered from the sea, with its two ADF aerial windows",
             credit="Photo: Krelnik / Wikimedia Commons / CC BY-SA 3.0",
             lines=("In memory of", "everyone lost aboard", "both Comets"),
             date_line="Off Elba, 10 Jan 1954 · near Naples, 8 Apr 1954")
COVER = dict(title="A TINY WINDOW TORE IT APART", kicker="THE COMET CRASHES · 1954", stat="27,000 FT", shot="s_impact", at=0.7)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("wind", S["s_fixes"]), 0.0, gain=0.14)
    bus.bed(A.ambience("room", DD["s_fixes"]), S["s_fixes"], gain=0.12)
    bus.bed(A.ambience("wind", S["s_twist"] - S["s_stakes"]), S["s_stakes"], gain=0.13)
    bus.bed(A.ambience("room", DD["s_twist"]), S["s_twist"], gain=0.12)
    bus.bed(A.ambience("wind", DD["s_pressure"] + DD["s_crack"]), S["s_pressure"], gain=0.13)
    bus.bed(A.ambience("room", S["s_photo"] - S["s_tank"] + 3.0), S["s_tank"], gain=0.12)
    # hook: jet roar, the tear, metal flying
    bus.add(A.engine(1.2, 1.4), 0.0, gain=0.45, pan=0.2)
    bus.add(A.metal_snap(), SH.T_HOOK, gain=0.85)
    bus.add(A.wind(1.4, 0.9), SH.T_HOOK + 0.05, gain=0.55, pan=-0.3)
    bus.add(A.metal_groan(1.0, 1.2), SH.T_HOOK + 0.2, gain=0.4, pan=0.3)
    # fixes: tools, footsteps
    bus.add(A.footsteps(DD["s_fixes"], 1.8, "hard"), S["s_fixes"], gain=0.4, pan=-0.3)
    bus.add(A.impact("metal", 0.3), S["s_fixes"] + 0.4, gain=0.3, pan=0.3)
    bus.add(A.impact("metal", 0.25), S["s_fixes"] + 1.2, gain=0.3, pan=0.3)
    # stakes: boarding, engines idling, the counter
    bus.add(A.footsteps(DD["s_stakes"], 1.8, "hard"), S["s_stakes"], gain=0.35, pan=-0.2)
    bus.add(A.counter_ticks(0.9, 20), S["s_stakes"] + 0.15, gain=0.45, pan=0.2)
    bus.add(A.engine(DD["s_stakes"], 0.7), S["s_stakes"], gain=0.25, pan=0.4)
    # climb: jet, counter
    bus.add(A.engine(DD["s_climb"], 1.2), S["s_climb"], gain=0.4)
    bus.add(A.counter_ticks(1.1, 25), S["s_climb"], gain=0.4, pan=0.2)
    # impact
    bus.add(A.metal_snap(), S["s_impact"] + SH.T_IMP, gain=1.0)
    bus.add(A.impact("metal", 1.2), S["s_impact"] + SH.T_IMP + 0.02, gain=0.8)
    bus.add(A.wind(2.4, 1.0), S["s_impact"] + SH.T_IMP + 0.1, gain=0.6, pan=-0.2)
    bus.add(A.metal_groan(1.6, 0.8), S["s_impact"] + SH.T_IMP + 0.5, gain=0.45, pan=0.3)
    # return: take-off roar, counter
    bus.add(A.engine(DD["s_return"], 1.5), S["s_return"], gain=0.5, pan=-0.2)
    bus.add(A.counter_ticks(0.6, 10), S["s_return"], gain=0.4, pan=0.2)
    bus.add(A.whoosh("riser"), S["s_return"] + 0.6, gain=0.3)
    # second: night, the hum, the tear, the counter
    bus.add(A.engine(SH.T_SEC, 1.1), S["s_second"], gain=0.35)
    bus.add(A.metal_snap(), S["s_second"] + SH.T_SEC, gain=0.85)
    bus.add(A.wind(2.0, 0.9), S["s_second"] + SH.T_SEC + 0.1, gain=0.5, pan=0.3)
    bus.add(A.splash(1.0), S["s_second"] + SH.T_SEC + 1.6, gain=0.4, pan=0.3)
    bus.add(A.counter_ticks(0.8, 21), S["s_second"] + 3.3, gain=0.4, pan=0.2)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.1, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.footsteps(1.0, 1.6, "hard"), S["s_twist"] + 1.5, gain=0.25, pan=0.4)
    # pressure: the cabin breathing in and out, the hull creaking
    bus.add(A.whoosh("riser"), S["s_pressure"], gain=0.35)
    for k in range(3):
        bus.add(A.creak(0.6, "metal"), S["s_pressure"] + 0.7 + k * 1.4, gain=0.4, pan=0.3 - 0.3 * k)
    bus.add(A.gas_hiss(DD["s_pressure"]), S["s_pressure"], gain=0.2)
    # crack: ticking, freeze
    bus.add(A.metal_groan(1.0, 1.4), S["s_crack"] + 0.1, gain=0.4)
    bus.add(A.tick(1.2), S["s_crack"] + 0.5, gain=0.4)
    bus.add(A.camera_flash(), S["s_crack"] + 0.9, gain=0.4)
    bus.add(A.pop(), S["s_crack"] + 1.0, gain=0.35, pan=0.3)
    # tank: pumps, counter, the split and the water
    bus.add(A.counter_ticks(2.2, 30), S["s_tank"] + 0.2, gain=0.4, pan=0.2)
    bus.add(A.bubbles(2.5), S["s_tank"], gain=0.3, pan=-0.3)
    bus.add(A.metal_snap(), S["s_tank"] + SH.T_SPLIT, gain=0.8)
    bus.add(A.water_rush(1.2, 0.6), S["s_tank"] + SH.T_SPLIT + 0.05, gain=0.6)
