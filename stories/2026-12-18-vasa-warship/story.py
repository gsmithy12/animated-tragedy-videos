import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_impact, SH.s_toll, SH.s_real, SH.s_test, SH.s_roll, SH.s_xray, SH.s_seabed]
BOUNDS = [0, 4.55, 6.80, 10.46, 15.56, 17.43, 19.61, 22.77, 25.72, 30.25, 33.73, 36.12]
CAPS = [(0.0, "Sweden's mightiest warship"), (1.55, "sank in front of a crowd."),
        (3.38, "64 guns."), (4.78, "10 August 1628."),
        (6.89, "Her maiden voyage."), (8.19, "She sailed just 1,300 metres."),
        (10.60, "A gust hit her."), (11.66, "She heeled over..."),
        (13.19, "Water roared through"), (14.35, "her open gunports."),
        (15.72, "About 30 people died."),
        (17.66, "But the real killer"), (18.55, "wasn't the wind."),
        (19.76, "Before she sailed,"), (20.94, "30 men ran across her deck."),
        (22.90, "She rolled so hard,"), (24.56, "the test was stopped."),
        (25.85, "She was too tall."), (27.13, "Too heavy up top."),
        (28.63, "They sent her to sea anyway."),
        (30.39, "She lay underwater for"), (31.70, "333 years."),
        (33.82, "This is what they brought back up.")]
HILITE = {"64", "1628", "1,300", "30", "333", "gust", "gunports", "stopped", "tall", "anyway", "crowd"}
BANNER = "THE VASA · 1628"
HOOK = ["SANK IN FRONT", "OF A CROWD"]

LOOK = "noir"
MUSIC = "brutal"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_HIT, 1.0), (S["s_hook"] + 0.6, 0.45), (S["s_roll"] + SH.T_STOP, 0.35)]
WHIPS = {2: 1, 6: -1, 9: 1}

PHOTO = dict(path="photos/vasa.jpg",
             caption="The Vasa today, raised in 1961 and kept in the Vasa Museum, Stockholm",
             credit="Photo: JavierKohen / Wikimedia Commons / CC BY-SA 3.0",
             lines=("In memory of", "about 30 people", "who lost their lives"),
             date_line="Stockholm harbour · 10 August 1628")
COVER = dict(title="THE TEST SAID NO", kicker="THE VASA · 1628", stat="1,300 M", shot="s_impact", at=0.55)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("sea", S["s_seabed"]), 0.0, gain=0.13)
    bus.bed(A.ambience("underground", DD["s_seabed"]), S["s_seabed"], gain=0.12)
    # hook: creaking hull, water pouring in, the crowd gasps
    bus.add(A.creak(1.2, "wood"), 0.1, gain=0.55, pan=-0.1)
    bus.add(A.water_rush(4.0, 0.8), 0.2, gain=0.5, pan=-0.2)
    bus.add(A.crowd(2.5, "gasp"), 0.4, gain=0.4, pan=-0.6)
    bus.add(A.wind(4.0, 0.8), 0.0, gain=0.3, pan=0.4)
    # map
    bus.add(A.whoosh("deep"), S["s_map"] + 0.1, gain=0.45)
    bus.add(A.hit(), S["s_map"] + 1.6, gain=0.35)
    # stakes: cheering crowd, the ship's bow wave, the metre counter
    bus.add(A.crowd(3.0, "cheer"), S["s_stakes"] + 0.0, gain=0.35, pan=-0.6)
    bus.add(A.splash(0.4), S["s_stakes"] + 1.0, gain=0.3, pan=0.4)
    bus.add(A.counter_ticks(2.0, 26), S["s_stakes"] + 1.4, gain=0.4, pan=0.2)
    # impact: the gust, the heel, water through the gunports
    bus.add(A.wind(2.0, 1.0), S["s_impact"] + 0.1, gain=0.55, pan=0.5)
    bus.add(A.creak(1.4, "wood"), S["s_impact"] + 0.5, gain=0.6)
    bus.add(A.impact("body_of_water", 1.0), S["s_impact"] + SH.T_HIT, gain=0.95)
    bus.add(A.water_rush(3.2, 1.0), S["s_impact"] + SH.T_HIT + 0.1, gain=0.65, pan=-0.3)
    bus.add(A.crowd(2.0, "gasp"), S["s_impact"] + SH.T_HIT + 0.4, gain=0.3, pan=0.5)
    # toll
    bus.add(A.bubbles(1.8), S["s_toll"] + 0.0, gain=0.5)
    bus.add(A.wave_crash(0.6), S["s_toll"] + 0.3, gain=0.4, pan=-0.2)
    bus.add(A.counter_ticks(0.9, 12), S["s_toll"] + 0.2, gain=0.4, pan=0.2)
    # real photo: the twist lands
    bus.add(A.camera_flash(), S["s_real"] + 0.02, gain=0.45)
    bus.add(A.hit(), S["s_real"] + 0.25, gain=0.6)
    bus.add(A.sub_drop(), S["s_real"] + 0.9, gain=0.6)
    # test: the men running across the deck, the hull creaking
    bus.add(A.footsteps(3.1, 6.0, "wood"), S["s_test"] + 0.0, gain=0.6)
    bus.add(A.counter_ticks(0.9, 12), S["s_test"] + 1.0, gain=0.4, pan=0.2)
    bus.add(A.creak(1.6, "wood"), S["s_test"] + 1.2, gain=0.5, pan=-0.3)
    # roll: the ship rolling, the test stopped
    bus.add(A.creak(1.6, "wood"), S["s_roll"] + 0.1, gain=0.6, pan=-0.3)
    bus.add(A.water_rush(1.4, 0.5), S["s_roll"] + 0.6, gain=0.35, pan=-0.4)
    bus.add(A.stamp(), S["s_roll"] + SH.T_STOP, gain=0.6)
    # x-ray
    bus.add(A.whoosh("riser"), S["s_xray"] + 0.0, gain=0.4)
    bus.add(A.wind(3.0, 0.6), S["s_xray"] + 0.6, gain=0.3, pan=0.5)
    for k, dt in enumerate((0.9, 1.5, 2.0, 2.4)):
        bus.add(A.pop(), S["s_xray"] + dt, gain=0.35, pan=(0.3, 0.3, -0.3, -0.3)[k])
    bus.add(A.hit(), S["s_xray"] + 2.9, gain=0.55)
    # seabed
    bus.add(A.bubbles(3.0), S["s_seabed"] + 0.0, gain=0.45)
    bus.add(A.counter_ticks(2.4, 30), S["s_seabed"] + 0.4, gain=0.35, pan=0.2)
    bus.add(A.creak(1.0, "wood"), S["s_seabed"] + 1.4, gain=0.3, pan=-0.4)
