import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_thin, SH.s_rain, SH.s_burst, SH.s_town, SH.s_wedge, SH.s_slide, SH.s_toll]
BOUNDS = [0, 1.75, 4.30, 7.61, 11.10, 14.56, 17.78, 20.67, 25.69, 29.06, 31.45, 33.55]
CAPS = [(0.0, "The concrete wasn't the problem."), (1.95, "The rock under it was."),
        (3.80, "50 million cubic metres of water"), (5.90, "hung above a town."),
        (7.90, "The wall was 1.5 metres thick"), (10.30, "at the top."),
        (11.35, "Weeks of rain filled the lake"), (13.00, "almost to the brim."),
        (14.82, "Just after nine at night,"), (16.50, "the dam burst..."), (18.15, "and the flood reached Fréjus"), (19.60, "in minutes."),
        (20.92, "The real cause hid in the rock."), (22.90, "A fault had boxed in"), (24.20, "a giant wedge."),
        (25.95, "Water pushed up from underneath,"), (27.73, "and the wedge slid."),
        (29.30, "423 people died."), (31.70, "This is what was left of it.")]
CAP_END = 33.3
HILITE = {"concrete", "rock", "50", "million", "1.5", "rain", "brim", "burst...", "burst", "fréjus", "minutes.", "real", "fault", "wedge.", "wedge", "slid.", "423", "died."}
PLACE = "FRÉJUS, FRANCE · 1959"
BANNER = "MALPASSET DAM · 1959"
HOOK = ["IT WASN'T", "THE CONCRETE"]
ATMOS = {"default": "rain", 4: "storm", 7: "mist", 8: "mist", 9: "mist"}
LOOK = "noir"
MUSIC = "brutal"
IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_hook"] + 0.75, 0.8), (S["s_town"] + SH.T_HIT, 1.0), (S["s_slide"] + SH.T_SLIDE, 0.5)]
WHIPS = {3: 1, 5: -1, 9: 1}
PHOTO = dict(path="malpasset-dam.jpg",
             caption="What is left of the Malpasset Dam today, above the Reyran valley",
             credit="Photo: Esby / Wikimedia Commons / CC BY-SA 3.0",
             lines=("In memory of", "the 423 people", "who lost their lives"),
             date_line="Fréjus, France · 2 December 1959")
END_SHOT = None
COVER = dict(title="NOT THE CONCRETE. THE ROCK.", kicker="MALPASSET DAM · 1959", stat="423 DEAD", shot="s_hook", at=1.3)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("rain", S["s_wedge"]), 0.0, gain=0.14)
    bus.bed(A.ambience("night", S["s_photo"] - S["s_wedge"]), S["s_wedge"], gain=0.08)
    g = S["s_hook"]
    bus.add(A.creak(0.6, "metal"), g + 0.1, gain=0.35, pan=0.3)
    bus.add(A.collapse(2.0, 1.4), g + 0.75, gain=1.0, pan=0.2)
    bus.add(A.sub_drop(), g + 0.75, gain=0.7)
    bus.add(A.water_rush(2.0, 1.4), g + 0.9, gain=0.7)
    s = S["s_stakes"]
    bus.add(A.water_rush(3.2, 0.6), s, gain=0.4, pan=0.1)
    bus.add(A.counter_ticks(1.1, 22), s + 0.3, gain=0.45, pan=0.2)
    bus.add(A.hit(), s + 1.4, gain=0.45)
    h = S["s_thin"]
    bus.add(A.wind(3.4, 0.7), h, gain=0.35, pan=-0.3)
    bus.add(A.splash(0.5), h + 0.4, gain=0.3, pan=-0.5)
    bus.add(A.stamp(), h + 0.75, gain=0.45)
    bus.add(A.splash(0.4), h + 2.0, gain=0.25, pan=-0.5)
    r = S["s_rain"]
    bus.add(A.water_rush(3.4, 0.5), r, gain=0.35)
    bus.add(A.counter_ticks(2.6, 16), r + 0.3, gain=0.35, pan=0.2)
    bus.add(A.metal_groan(1.6, 0.6), r + 1.8, gain=0.35, pan=0.2)
    b = S["s_burst"]
    bus.add(A.water_rush(3.2, 1.3), b, gain=0.7, pan=A.sweep(-0.6, 0.6))
    bus.add(A.rubble(1.5), b + 0.4, gain=0.45, pan=0.2)
    bus.add(A.wave_crash(1.2), b + 1.2, gain=0.5, pan=-0.2)
    k = S["s_town"]
    bus.add(A.water_rush(2.8, 1.0), k, gain=0.5, pan=A.sweep(-0.8, 0.2))
    bus.add(A.impact("wood", 1.2), k + SH.T_HIT, gain=0.9, pan=-0.2)
    bus.add(A.wave_crash(1.3), k + SH.T_HIT, gain=0.8)
    bus.add(A.sub_drop(), k + SH.T_HIT, gain=0.8)
    bus.add(A.glass(1.0), k + SH.T_HIT + 0.1, gain=0.45, pan=0.3)
    w = S["s_wedge"]
    bus.add(A.sub_drop(), w + 0.2, gain=0.5)
    bus.add(A.hit(), w + 1.9, gain=0.55)
    bus.add(A.stamp(), w + 2.0, gain=0.4, pan=0.3)
    bus.add(A.stamp(), w + 3.3, gain=0.4, pan=-0.3)
    x = S["s_slide"]
    bus.add(A.bubbles(2.2), x + 0.2, gain=0.4)
    bus.add(A.creak(0.8, "wood"), x + SH.T_SLIDE - 0.6, gain=0.35, pan=0.3)
    bus.add(A.rubble(1.4), x + SH.T_SLIDE, gain=0.6, pan=0.3)
    bus.add(A.collapse(1.2, 1.0), x + SH.T_SLIDE, gain=0.6)
    bus.add(A.hit(), x + SH.T_SLIDE, gain=0.5)
    o = S["s_toll"]
    bus.add(A.wind(2.4, 0.3), o, gain=0.25)
    bus.add(A.counter_ticks(1.1, 20), o + 0.2, gain=0.45)
    bus.add(A.hit(), o + 1.3, gain=0.5)
