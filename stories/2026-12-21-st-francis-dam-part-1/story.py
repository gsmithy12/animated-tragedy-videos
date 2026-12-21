import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_wave, SH.s_stakes, SH.s_cracks, SH.s_leak, SH.s_mud, SH.s_engineer, SH.s_home, SH.s_keeper, SH.s_real, SH.s_twist, SH.s_end]
BOUNDS = [0, 2.14, 4.44, 7.63, 12.15, 15.59, 19.67, 23.27, 24.58, 28.14, 29.80, 32.64, 36.9]
CAPS = [(0.0, 'They declared this dam safe.'), (2.36, 'That same night,'), (3.47, 'it collapsed.'), (4.69, 'It held back'), (5.62, '12 billion gallons of water.'), (7.88, 'The concrete had already cracked.'), (9.92, 'Workers plugged the gaps,'), (11.19, 'and kept filling.'), (12.4, 'Days after the lake filled,'), (13.96, 'the keeper found a new leak.'), (15.83, 'The water looked muddy.'), (17.49, 'The ground itself could be'), (18.67, 'washing away.'), (19.91, 'The chief engineer rushed over.'), (21.83, 'He found no danger...'), (23.63, 'and went home.'), (24.88, 'The keeper stayed.'), (26.11, 'His cottage was a quarter mile below.'), (28.38, 'But the real danger'), (29.91, "wasn't that leak."), (31.14, 'It was on the other side.'), (32.88, 'Just before midnight,'), (34.04, 'the power line went dead.')]
CAP_LAST = True
CAP_END = 36.2
HILITE = {"safe", "collapsed", "12", "billion", "cracked", "new", "leak", "muddy", "washing", "away", "no", "danger", "stayed", "other", "side", "dead"}
HOOK_Y = 330
PLACE = "CALIFORNIA, USA · 1928"
BANNER = "ST. FRANCIS DAM · PART 1"
HOOK = ["DECLARED SAFE", "THAT SAME DAY"]
LOOK = "clean"
MUSIC = "dread"
IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_hook"] + SH.T_GO, 1.0), (S["s_wave"] + SH.T_STA, 0.7), (S["s_twist"] + 1.5, 0.35), (S["s_end"] + SH.T_OUT, 0.3)]
MUSIC_PEAK = 29.8
WHIPS = {4: 1, 6: -1, 10: 1}
PHOTO = None
END_SHOT = None
COVER = dict(title="DECLARED SAFE. GONE THAT NIGHT", kicker="ST. FRANCIS DAM · 1928 · PART 1", stat="PART 2 TOMORROW", shot="s_hook", at=0.85)
VO = "vo.mp3"
def sound(bus, S, DD, A):
    end = 36.9
    bus.bed(A.ambience("wind", end), 0.0, gain=0.12)
    bus.bed(A.ambience("night", end - S["s_keeper"]), S["s_keeper"], gain=0.10)
    g = S["s_hook"]
    bus.add(A.gas_hiss(0.8), g, gain=0.3, pan=0.3)
    bus.add(A.collapse(2.4, 1.4), g + SH.T_GO, gain=1.0, pan=0.2)
    bus.add(A.sub_drop(), g + SH.T_GO, gain=0.7)
    bus.add(A.water_rush(4.0, 1.4), g + SH.T_GO + 0.2, gain=0.75)
    w = S["s_wave"]
    bus.add(A.impact("concrete", 1.2), w + SH.T_STA, gain=0.8, pan=0.2)
    bus.add(A.glass(1.0), w + SH.T_STA + 0.05, gain=0.5, pan=0.3)
    bus.add(A.wave_crash(1.2), w + SH.T_STA, gain=0.6)
    s = S["s_stakes"]
    bus.add(A.water_rush(3.0, 0.4), s, gain=0.25)
    bus.add(A.counter_ticks(1.1, 24), s + 0.35, gain=0.45, pan=0.2)
    bus.add(A.hit(), s + 1.45, gain=0.4)
    c = S["s_cracks"]
    bus.add(A.impact("concrete", 0.5), c + 0.05, gain=0.5, pan=-0.3)
    bus.add(A.rubble(1.2), c + 0.15, gain=0.4, pan=0.2)
    bus.add(A.creak(0.7, "wood"), c + 1.4, gain=0.35)
    bus.add(A.stamp(), c + 2.25, gain=0.45)
    bus.add(A.creak(0.6, "wood"), c + 3.3, gain=0.3, pan=0.3)
    k = S["s_leak"]
    bus.add(A.footsteps(1.4, 2.0, "gravel"), k, gain=0.45, pan=-0.4)
    bus.add(A.water_rush(3.4, 0.5), k + 0.2, gain=0.45, pan=0.3)
    bus.add(A.pop(), k + 1.9, gain=0.4)
    m = S["s_mud"]
    bus.add(A.water_rush(4.0, 0.5), m, gain=0.4, pan=0.3)
    bus.add(A.bubbles(1.8), m + 0.3, gain=0.4)
    bus.add(A.rubble(1.8), m + 1.7, gain=0.45, pan=-0.2)
    bus.add(A.hit(), m + 1.8, gain=0.5)
    e = S["s_engineer"]
    bus.add(A.engine(1.1, 1.0), e, gain=0.45, pan=A.sweep(-0.8, -0.2))
    bus.add(A.footsteps(0.75, 2.0, "gravel"), e + 1.0, gain=0.45)
    bus.add(A.stamp(), e + 2.15, gain=0.65)
    h = S["s_home"]
    bus.add(A.engine(1.3, 1.2), h, gain=0.5, pan=A.sweep(-0.4, 0.8))
    p = S["s_keeper"]
    bus.add(A.creak(0.6, "wood"), p + 0.4, gain=0.3, pan=-0.4)
    bus.add(A.pop(), p + 1.35, gain=0.4)
    bus.add(A.water_rush(3.0, 0.2), p + 0.5, gain=0.15)
    bus.add(A.camera_flash(), S["s_real"] + 0.02, gain=0.5)
    x = S["s_twist"]
    bus.add(A.water_rush(1.3, 0.4), x, gain=0.3, pan=-0.5)
    bus.add(A.sub_drop(), x + 1.3, gain=0.75)
    bus.add(A.hit(), x + 1.5, gain=0.6, pan=0.3)
    bus.add(A.rubble(1.3), x + 1.4, gain=0.55, pan=0.5)
    q = S["s_end"]
    bus.add(A.clock(2.2, 60), q, gain=0.5)
    bus.add(A.electric(0.7), q + SH.T_OUT - 0.45, gain=0.55, pan=0.3)
    bus.add(A.metal_snap(), q + SH.T_OUT, gain=0.6)
    bus.add(A.sub_drop(), q + SH.T_OUT + 0.05, gain=0.8)
    bus.add(A.hit(), q + SH.T_OUT + 0.35, gain=0.6)
