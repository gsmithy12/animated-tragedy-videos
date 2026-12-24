import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_torch, SH.s_brake, SH.s_impact, SH.s_toll, SH.s_twist, SH.s_wall, SH.s_lahar, SH.s_after]
BOUNDS = [0, 2.95, 5.2, 8.03, 11.13, 13.28, 16.53, 19.42, 22.74, 25.96, 30.24, 32.43, 35.26]
CAPS = [(0.0, "The bridge was already gone,"), (1.65, "and the night express didn't know."), (3.67, "285 people were on board."),
        (6.49, "It was Christmas Eve."), (8.03, "A passing driver ran down the track,"), (9.96, "waving a torch."),
        (11.38, "The train braked."), (12.55, "Too late."), (13.53, "The engine and six carriages"), (14.97, "went into the river..."),
        (16.90, "151 people died."), (19.68, "The real cause"), (20.85, "was a volcano's crater lake."),
        (22.99, "Its wall of ash and ice"), (24.9, "had collapsed."), (26.21, "A torrent of mud tore out a bridge pier,"),
        (28.7, "minutes before the train."), (30.49, "Twenty people were never found."), (32.68, "This is what was left"),
        (33.95, "of the bridge.")]
HILITE = {"gone", "285", "christmas", "eve", "torch", "too", "late", "six", "river", "151", "died", "real", "cause", "volcano's",
          "crater", "lake", "ash", "ice", "collapsed", "mud", "pier", "minutes", "twenty", "never", "found"}
PLACE = "TANGIWAI, NEW ZEALAND · 1953"
BANNER = "TANGIWAI · 1953"
HOOK = ["THE BRIDGE", "WAS GONE"]

LOOK = "ink"
MUSIC = "brutal"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_hook"] + SH.hook_hit(), 0.7), (S["s_impact"] + SH.T_HIT, 1.0),
                         (S["s_wall"] + SH.T_BR, 0.5), (S["s_lahar"] + SH.T_PIER, 0.6)]
MUSIC_PEAK = None
WHIPS = {3: 1, 7: -1, 10: 1}

PHOTO = dict(path="photos/tangiwai.jpg",
             caption="The broken Tangiwai rail bridge and the wrecked carriages in the Whangaehu River, 1953",
             credit="Photo: unknown photographer / NZHistory via Wikimedia Commons / public domain",
             lines=("In memory of", "the 151 people", "who lost their lives"),
             date_line="Tangiwai, New Zealand · 24 December 1953")
LOOK_SKIP = {8}
COVER = dict(title="THE BRIDGE WAS ALREADY GONE", kicker="TANGIWAI · 1953", stat="151 DEAD", shot="s_hook", at=1.6)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    end = S.get("s_photo", S.get("s_end", 32.43))
    bus.bed(A.ambience("wind", end), 0.0, gain=0.10)
    g = S["s_hook"]; hh = SH.hook_hit()
    bus.add(A.engine(2.0, 0.7), g, gain=0.35, pan=-0.3)
    bus.add(A.water_rush(3.0, 1.0), g, gain=0.35, pan=0.2)
    bus.add(A.metal_groan(0.8, 0.8), g + hh - .4, gain=0.5)
    bus.add(A.splash(1.4), g + hh, gain=0.9)
    bus.add(A.impact("metal", 1.2), g + hh, gain=0.6)
    m = S["s_map"]
    bus.add(A.engine(2.2, 0.5), m, gain=0.2, pan=-0.4)
    bus.add(A.stamp(), m + 1.2, gain=0.4)
    s = S["s_stakes"]
    bus.add(A.engine(2.8, 0.6), s, gain=0.35, pan=A.sweep(0.5, -0.5))
    bus.add(A.counter_ticks(0.9, 20), s + 0.1, gain=0.45)
    bus.add(A.stamp(), s + 1.1, gain=0.45)
    bus.add(A.steam(1.5), s + 1.6, gain=0.25, pan=0.4)
    o = S["s_torch"]
    bus.add(A.footsteps(SH.RUN_T1, 5.0, "gravel"), o, gain=0.5, pan=0.3)
    bus.add(A.breath(), o + 0.8, gain=0.35)
    bus.add(A.engine(3.0, 0.8), o, gain=0.4, pan=-0.6)
    bus.add(A.steam(1.2), o + 1.6, gain=0.3, pan=-0.5)
    b = S["s_brake"]
    bus.add(A.metal_groan(2.0, 1.6), b, gain=0.7)
    bus.add(A.steam(1.8), b + 0.2, gain=0.5, pan=0.3)
    bus.add(A.engine(2.0, 0.6), b, gain=0.4)
    bus.add(A.hit(), b + 1.42, gain=0.6)
    i = S["s_impact"]; th = SH.T_HIT
    bus.add(A.metal_groan(1.2, 0.7), i, gain=0.6)
    bus.add(A.water_rush(3.0, 1.2), i, gain=0.5)
    bus.add(A.splash(1.8), i + th, gain=1.0)
    bus.add(A.impact("metal", 1.6), i + th, gain=0.9)
    bus.add(A.sub_drop(), i + th, gain=0.8)
    bus.add(A.wave_crash(1.2), i + th + 0.6, gain=0.6, pan=0.3)
    t = S["s_toll"]
    bus.add(A.water_rush(2.9, 0.6), t, gain=0.35)
    bus.add(A.counter_ticks(1.0, 22), t + 0.3, gain=0.45)
    bus.add(A.crowd(2.5, "murmur"), t + 0.3, gain=0.2, pan=-0.4)
    w = S["s_twist"]
    bus.add(A.hit(), w + 0.2, gain=0.7)
    bus.add(A.sub_drop(), w + 0.35, gain=0.6)
    bus.add(A.wind(3.0, 0.4), w, gain=0.25)
    bus.add(A.stamp(), w + 1.3, gain=0.4)
    k = S["s_wall"]
    bus.add(A.creak(0.8, "wood"), k + 0.3, gain=0.4)
    bus.add(A.rubble(1.5), k + SH.T_BR, gain=0.7)
    bus.add(A.water_rush(2.0, 1.0), k + SH.T_BR + 0.1, gain=0.6)
    bus.add(A.tick(1.0), k + 0.1, gain=0.3)
    l = S["s_lahar"]
    bus.add(A.water_rush(4.2, 1.4), l, gain=0.8)
    bus.add(A.rubble(2.0), l + 0.5, gain=0.4, pan=-0.3)
    bus.add(A.collapse(1.8, 1.0), l + SH.T_PIER, gain=0.8)
    bus.add(A.splash(1.2), l + SH.T_PIER + 0.55, gain=0.6, pan=0.3)
    bus.add(A.hit(), l + 2.6, gain=0.5)
    a = S["s_after"]
    bus.add(A.water_rush(2.2, 0.3), a, gain=0.3)
    bus.add(A.counter_ticks(0.7, 12), a + 0.2, gain=0.4)
    bus.add(A.creak(0.6, "metal"), a + 1.0, gain=0.25, pan=0.4)
