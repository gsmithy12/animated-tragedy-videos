import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_clock, SH.s_stakes, SH.s_height, SH.s_cottage, SH.s_station, SH.s_sea, SH.s_toll, SH.s_blame, SH.s_twist, SH.s_real, SH.s_xray]
BOUNDS = [0, 2.31, 3.60, 6.70, 10.20, 14.67, 16.97, 20.18, 23.07, 26.23, 27.72, 29.31, 33.54, 37.4]
CAPS = [(0.0, 'Declared safe that morning.'), (1.70, 'Gone before midnight.'), (3.85, '12 billion gallons'), (4.98, 'broke loose in the dark.'),
        (7.07, 'The wave stood'), (7.98, '140 feet high.'), (10.60, "The keeper's cottage,"), (11.80, 'a quarter mile below,'), (13.75, 'was first.'),
        (14.83, 'Minutes later,'), (15.42, 'a power station was crushed...'), (17.34, 'The flood ran'), (17.99, 'more than 50 miles, to the sea.'),
        (20.44, 'More than 400 people died.'), (23.32, 'For decades,'), (24.23, 'the leaking side got the blame.'),
        (26.49, 'But the real killer'), (27.81, 'was the other hillside.'), (29.55, 'It sat on an ancient landslide.'), (31.98, 'The full lake woke it.'),
        (33.79, 'Only the middle of the dam'), (34.97, 'was left standing.')]
CAP_END = 35.8
HILITE = {"safe", "gone", "midnight", "12", "billion", "140", "feet", "first", "crushed", "50", "sea", "400", "died", "blame", "real", "killer", "hillside", "ancient", "landslide", "woke", "middle", "standing"}
PLACE = "CALIFORNIA, USA · 1928"
BANNER = "ST. FRANCIS DAM · PART 2"
HOOK = ["DECLARED SAFE", "GONE BY MIDNIGHT"]
LOOK = "clean"
MUSIC = "brutal"
IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_hook"] + SH.T_GO, 0.8), (S["s_cottage"] + SH.T_HIT, 1.0), (S["s_station"] + SH.T_STA, 0.7), (S["s_toll"] + 0.35, 0.5), (S["s_xray"] + SH.T_SLIDE, 0.45)]
MUSIC_PEAK = 13.70
WHIPS = {3: 1, 6: -1, 9: 1}
PHOTO = dict(path="photos/after2.jpg",
             caption="What was left of the St. Francis Dam after the collapse, 1928",
             credit="Photo: Wikimedia Commons / public domain",
             lines=("In memory of", "more than 400 people", "who lost their lives"),
             date_line="San Francisquito Canyon, California · 12–13 March 1928")
END_SHOT = None
COVER = dict(title="A 140 FT WAVE AT MIDNIGHT", kicker="ST. FRANCIS DAM · 1928 · PART 2", stat="400+ DEAD", shot="s_cottage", at=3.2)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    end = S["s_photo"]
    bus.bed(A.ambience("wind", end), 0.0, gain=0.12)
    bus.bed(A.ambience("night", S["s_sea"]), 0.0, gain=0.08)
    g = S["s_hook"]
    bus.add(A.gas_hiss(0.8), g, gain=0.3, pan=0.3)
    bus.add(A.collapse(2.4, 1.4), g + SH.T_GO, gain=1.0, pan=0.2)
    bus.add(A.sub_drop(), g + SH.T_GO, gain=0.7)
    bus.add(A.water_rush(3.0, 1.4), g + SH.T_GO + 0.2, gain=0.7)
    c = S["s_clock"]
    bus.add(A.clock(1.2, 60), c, gain=0.5)
    bus.add(A.electric(0.5), c + 0.3, gain=0.5, pan=0.2)
    bus.add(A.metal_snap(), c + 0.55, gain=0.55)
    s = S["s_stakes"]
    bus.add(A.water_rush(3.2, 1.2), s, gain=0.6)
    bus.add(A.counter_ticks(1.2, 24), s + 0.25, gain=0.45, pan=0.2)
    bus.add(A.rubble(1.4), s + 0.5, gain=0.45, pan=0.3)
    bus.add(A.hit(), s + 1.45, gain=0.45)
    h = S["s_height"]
    bus.add(A.wave_crash(1.6), h + 0.1, gain=0.6, pan=-0.4)
    bus.add(A.water_rush(3.5, 1.2), h, gain=0.55, pan=A.sweep(-0.6, 0.2))
    bus.add(A.counter_ticks(1.1, 20), h + 0.3, gain=0.45, pan=0.2)
    bus.add(A.hit(), h + 1.4, gain=0.45)
    k = S["s_cottage"]
    bus.add(A.creak(0.6, "wood"), k + 0.4, gain=0.3, pan=-0.4)
    bus.add(A.water_rush(3.5, 0.9), k + 0.2, gain=0.45, pan=A.sweep(-0.8, 0.0))
    bus.add(A.impact("wood", 1.2), k + SH.T_HIT, gain=0.9, pan=-0.2)
    bus.add(A.wave_crash(1.2), k + SH.T_HIT, gain=0.8)
    bus.add(A.sub_drop(), k + SH.T_HIT, gain=0.8)
    w = S["s_station"]
    bus.add(A.water_rush(2.3, 1.0), w, gain=0.5, pan=A.sweep(-0.6, 0.4))
    bus.add(A.impact("concrete", 1.2), w + SH.T_STA, gain=0.8, pan=0.2)
    bus.add(A.glass(1.0), w + SH.T_STA + 0.05, gain=0.5, pan=0.3)
    bus.add(A.electric(0.6), w + SH.T_STA, gain=0.5, pan=0.3)
    e = S["s_sea"]
    bus.bed(A.ambience("wind", 3.3), e, gain=0.12)
    bus.add(A.water_rush(3.2, 0.8), e, gain=0.5, pan=A.sweep(-0.6, 0.6))
    bus.add(A.rubble(1.5), e + 1.2, gain=0.35, pan=0.2)
    bus.add(A.stamp(), e + 1.8, gain=0.4)
    o = S["s_toll"]
    bus.add(A.wave_crash(1.2), o + 0.3, gain=0.7, pan=-0.3)
    bus.add(A.impact("wood", 0.8), o + 0.35, gain=0.6)
    bus.add(A.counter_ticks(1.0, 20), o + 1.0, gain=0.45)
    bus.add(A.hit(), o + 2.05, gain=0.5)
    b = S["s_blame"]
    bus.add(A.water_rush(3.0, 0.5), b, gain=0.35, pan=0.3)
    bus.add(A.footsteps(0.6, 2.0, "gravel"), b + 0.1, gain=0.3, pan=-0.4)
    bus.add(A.stamp(), b + 1.2, gain=0.55)
    x = S["s_twist"]
    bus.add(A.sub_drop(), x + 0.2, gain=0.75)
    bus.add(A.hit(), x + 0.3, gain=0.6, pan=0.3)
    bus.add(A.rubble(1.2), x + 0.4, gain=0.45, pan=0.5)
    bus.add(A.camera_flash(), S["s_real"] + 0.02, gain=0.5)
    y = S["s_xray"]
    bus.add(A.water_rush(4.0, 0.4), y, gain=0.35, pan=-0.4)
    bus.add(A.bubbles(2.0), y + 0.4, gain=0.35)
    bus.add(A.creak(0.8, "wood"), y + SH.T_SLIDE - 0.6, gain=0.35, pan=0.4)
    bus.add(A.rubble(1.5), y + SH.T_SLIDE, gain=0.6, pan=0.4)
    bus.add(A.collapse(1.5, 1.0), y + SH.T_SLIDE, gain=0.6, pan=0.3)
