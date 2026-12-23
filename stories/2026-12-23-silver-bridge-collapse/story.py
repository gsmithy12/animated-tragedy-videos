import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_stakes, SH.s_snap, SH.s_topple, SH.s_impact, SH.s_toll, SH.s_real, SH.s_twist, SH.s_bar, SH.s_crack, SH.s_link, SH.s_hidden, SH.s_after]
BOUNDS = [0, 2.97, 5.04, 6.84, 8.34, 11.28, 14.75, 16.31, 17.34, 19.34, 21.78, 25.01, 27.48, 31.09, 34.22]
CAPS = [(0.0, "A rush-hour bridge"), (1.05, "just folded into the Ohio River."), (3.23, "37 vehicles were on it."),
        (5.30, "The steel chains let go."), (7.03, "The towers toppled."), (8.60, "In about a minute,"), (9.65, "the whole span was gone..."),
        (11.66, "46 people died."), (13.21, "Two were never found."), (15.00, "The real cause"), (16.31, "wasn't the traffic."),
        (17.53, "It was one steel bar."), (19.59, "It had a crack"), (20.50, "a tenth of an inch deep."), (22.03, "Each link had just two bars."),
        (24.01, "No backup."), (25.26, "The crack hid where"), (26.20, "no inspector could see."), (27.74, "It led to America's first"),
        (29.20, "national bridge inspections."), (31.34, "This is all that was left"), (32.50, "of the Silver Bridge.")]
CAP_END = 33.8
HILITE = {"rush-hour", "folded", "37", "chains", "toppled", "minute", "gone", "46", "died", "never", "found", "real", "cause",
          "traffic", "one", "steel", "bar", "crack", "tenth", "two", "backup", "hid", "inspector", "first", "national", "inspections", "silver"}
PLACE = "OHIO RIVER, USA · 1967"
BANNER = "THE SILVER BRIDGE · 1967"
HOOK = ["RUSH HOUR.", "THEN IT FELL"]
LOOK = "ink"
MUSIC = "brutal"
IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_hook"] + SH.T_GO, 0.7), (S["s_snap"] + SH.T_SNAP, 0.7), (S["s_topple"] + 0.3, 0.5),
                         (S["s_impact"] + SH.T_HIT, 1.0), (S["s_link"] + SH.T_B1, 0.35), (S["s_link"] + SH.T_B2, 0.45)]
MUSIC_PEAK = None
WHIPS = {2: 1, 7: -1, 10: 1}
LOOK_SKIP = {6}
PHOTO = None
END_SHOT = SH.s_end
COVER = dict(title="A RUSH-HOUR BRIDGE FELL", kicker="THE SILVER BRIDGE · 1967", stat="46 DEAD", shot="s_hook", at=1.9)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    end = S.get("s_photo", 31.09)
    bus.bed(A.ambience("wind", end), 0.0, gain=0.10)
    bus.bed(A.ambience("city", S["s_impact"]), 0.0, gain=0.08)
    g = S["s_hook"]
    bus.add(A.engine(2.0, 0.6), g, gain=0.25, pan=-0.3)
    bus.add(A.metal_snap(), g + SH.T_GO, gain=0.8, pan=0.4)
    bus.add(A.collapse(2.2, 1.3), g + SH.T_GO + 0.2, gain=0.9, pan=0.1)
    bus.add(A.splash(1.2), g + 1.6, gain=0.6, pan=0.2)
    s = S["s_stakes"]
    bus.add(A.engine(2.1, 0.5), s, gain=0.35, pan=A.sweep(0.5, -0.5))
    bus.add(A.counter_ticks(1.1, 20), s + 0.2, gain=0.45, pan=0.2)
    bus.add(A.hit(), s + 1.3, gain=0.4)
    n = S["s_snap"]
    bus.add(A.metal_groan(0.9, 0.8), n, gain=0.5, pan=0.2)
    bus.add(A.creak(0.5, "metal"), n + 0.3, gain=0.4, pan=0.3)
    bus.add(A.metal_snap(), n + SH.T_SNAP, gain=1.0)
    bus.add(A.sub_drop(), n + SH.T_SNAP, gain=0.6)
    o = S["s_topple"]
    bus.add(A.metal_groan(1.5, 0.6), o, gain=0.6, pan=0.4)
    bus.add(A.collapse(1.5, 1.2), o + 0.3, gain=0.8, pan=0.3)
    bus.add(A.splash(1.0), o + 0.9, gain=0.5, pan=0.4)
    i = S["s_impact"]
    bus.add(A.metal_groan(0.8, 0.7), i, gain=0.4)
    bus.add(A.splash(1.6), i + SH.T_HIT, gain=1.0)
    bus.add(A.wave_crash(1.4), i + SH.T_HIT + 0.05, gain=0.8)
    bus.add(A.impact("concrete", 1.4), i + SH.T_HIT, gain=0.8)
    bus.add(A.sub_drop(), i + SH.T_HIT, gain=0.8)
    bus.add(A.water_rush(2.0, 0.8), i + SH.T_HIT + 0.4, gain=0.4)
    t = S["s_toll"]
    bus.bed(A.ambience("sea", S["s_twist"] - t), t, gain=0.08)
    bus.add(A.water_rush(3.3, 0.4), t, gain=0.3, pan=-0.3)
    bus.add(A.counter_ticks(1.1, 22), t + 0.2, gain=0.45)
    bus.add(A.engine(2.5, 0.4), t + 0.5, gain=0.2, pan=0.4)
    bus.add(A.stamp(), t + 1.93, gain=0.5)
    bus.add(A.camera_flash(), S["s_real"] + 0.02, gain=0.5)
    bus.add(A.wind(1.5, 0.3), S["s_real"], gain=0.2)
    w = S["s_twist"]
    bus.add(A.engine(0.3, 0.5), w, gain=0.25)
    bus.add(A.hit(), w + 0.15, gain=0.6)
    bus.add(A.stamp(), w + 0.25, gain=0.5)
    b = S["s_bar"]
    bus.add(A.sub_drop(), b + 0.05, gain=0.8)
    bus.add(A.hit(), b + 0.4, gain=0.6, pan=0.3)
    bus.add(A.electric(0.6), b + 0.2, gain=0.3, pan=0.4)
    c = S["s_crack"]
    bus.add(A.creak(0.7, "metal"), c + 0.2, gain=0.45)
    bus.add(A.tick(1.4), c + 0.5, gain=0.4)
    bus.add(A.stamp(), c + 0.9, gain=0.5)
    k = S["s_link"]
    bus.add(A.metal_groan(1.0, 0.9), k + 0.1, gain=0.4)
    bus.add(A.metal_snap(), k + SH.T_B1, gain=0.8, pan=-0.2)
    bus.add(A.metal_groan(0.9, 1.2), k + SH.T_B1 + 0.2, gain=0.5)
    bus.add(A.metal_snap(), k + SH.T_B2, gain=0.9, pan=0.2)
    bus.add(A.sub_drop(), k + SH.T_B2, gain=0.6)
    h = S["s_hidden"]
    bus.add(A.wind(2.4, 0.5), h, gain=0.25)
    bus.add(A.electric(0.4), h + 0.8, gain=0.35, pan=0.3)
    bus.add(A.hit(), h + 1.0, gain=0.45)
    a = S["s_after"]
    bus.add(A.water_rush(3.5, 0.3), a, gain=0.25)
    bus.add(A.creak(0.6, "metal"), a + 0.6, gain=0.3, pan=0.4)
    bus.add(A.stamp(), a + 0.5, gain=0.45)
    bus.add(A.stamp(), a + 0.7, gain=0.4)
