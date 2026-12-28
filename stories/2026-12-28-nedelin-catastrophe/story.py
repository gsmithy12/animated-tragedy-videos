import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_toll, SH.s_leak, SH.s_crew, SH.s_commander, SH.s_impact, SH.s_fireball,
         SH.s_twist, SH.s_reset, SH.s_cover, SH.s_secret]
BOUNDS = [0, 2.8, 6.0, 9.2, 12.99, 15.94, 20.66, 22.62, 26.51, 28.74, 31.64, 34.36, 37.73]
CAPS = [(0.0, "A Soviet missile's engine fired"), (1.75, "with its crew still around it."),
        (3.67, "74 people died"), (5.0, "on the launch pad."),
        (7.14, "The rocket was fuelled, leaking,"), (8.9, "and 30 minutes from launch."),
        (10.78, "Dozens stayed on the pad to fix it."),
        (13.24, "Their commander sat metres away,"), (15.28, "watching."),
        (16.20, "Then the second stage roared to life..."), (19.37, "on top of the first."),
        (20.91, "A fireball swallowed the pad."),
        (22.86, "The real killer was one switch,"), (24.97, "left in the wrong position."),
        (26.77, "Resetting it fired the engine."),
        (28.99, "Moscow called it a plane crash."),
        (31.90, "It stayed secret for 29 years."),
        (34.62, "This is their memorial at Baikonur today.")]
HILITE = {"74", "leaking", "30", "dozens", "second", "fireball", "switch", "wrong", "fired", "plane", "29", "secret"}
PLACE = "BAIKONUR, KAZAKHSTAN (USSR) · 1960"
BANNER = "THE NEDELIN CATASTROPHE · 1960"
HOOK = ["ITS ENGINE FIRED", "CREW AROUND IT"]

ATMOS = {"default": "mist", 0: ["embers", "mist"], 5: ["embers", "ash"], 6: ["embers", "ash"], 7: "motes", 8: "motes",
         9: "motes", 10: ["ash", "mist"]}
LOOK = "ink"
MUSIC = "brutal"

IMPACTS = [(15.94 + SH.T_IMP + 0.42, 0.55)]
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_IMP + 0.3, 1.0), (S["s_hook"] + SH.T_HOOK + 0.45, 0.7),
                         (S["s_fireball"] + 0.1, 0.6), (S["s_twist"] + 0.1, 0.3), (S["s_cover"] + 1.2, 0.3)]
WHIPS = {3: 1, 7: -1, 9: 1}

PHOTO = dict(path="photos/nedelin-memorial.jpg",
             caption="The memorial in Baikonur to the rocket troops killed in the R-16 explosion of 24 October 1960",
             credit="Photo: Georgy Dolgopsky / Wikimedia Commons / CC BY-SA 4.0",
             lines=("In memory of", "everyone lost", "on pad 41"),
             date_line="Baikonur · 24 October 1960")
COVER = dict(title="IT FIRED WITH THEM ON THE PAD", kicker="THE NEDELIN CATASTROPHE · 1960", stat="74 DEAD", shot="s_impact", at=0.9)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("wind", S["s_twist"]), 0.0, gain=0.14)
    bus.bed(A.ambience("room", DD["s_twist"] + DD["s_reset"] + DD["s_cover"]), S["s_twist"], gain=0.12)
    bus.bed(A.ambience("wind", S["s_photo"] - S["s_secret"] + 3.0), S["s_secret"], gain=0.13)
    # hook: hum of the pad, the ignition, the blast
    bus.add(A.gas_hiss(SH.T_HOOK), 0.0, gain=0.25, pan=0.3)
    bus.add(A.engine(1.6, 1.6), SH.T_HOOK, gain=0.6)
    bus.add(A.explosion(1.2), SH.T_HOOK + 0.45, gain=0.85, pan=-0.1)
    bus.add(A.crowd(1.0, "gasp"), SH.T_HOOK + 0.15, gain=0.25, pan=0.3)
    # toll
    bus.add(A.counter_ticks(1.2, 25), S["s_toll"] + 0.15, gain=0.45, pan=0.2)
    bus.add(A.crowd(DD["s_toll"], "murmur"), S["s_toll"], gain=0.15, pan=-0.3)
    bus.add(A.creak(0.6, "metal"), S["s_toll"] + 1.6, gain=0.3, pan=0.4)
    # leak: drips, hissing, the countdown clock
    for k in range(5):
        bus.add(A.drip(), S["s_leak"] + 0.3 + k * 0.62, gain=0.4, pan=0.4)
    bus.add(A.gas_hiss(DD["s_leak"]), S["s_leak"], gain=0.25, pan=0.4)
    bus.add(A.clock(DD["s_leak"], 60), S["s_leak"], gain=0.3, pan=-0.2)
    # crew: tools, footsteps, voices
    bus.add(A.footsteps(DD["s_crew"], 1.8, "hard"), S["s_crew"], gain=0.4, pan=0.3)
    bus.add(A.impact("metal", 0.3), S["s_crew"] + 0.5, gain=0.3, pan=-0.2)
    bus.add(A.impact("metal", 0.25), S["s_crew"] + 1.3, gain=0.3, pan=-0.2)
    bus.add(A.crowd(DD["s_crew"], "murmur"), S["s_crew"], gain=0.14)
    # commander
    bus.add(A.creak(0.5, "wood"), S["s_commander"] + 0.3, gain=0.35, pan=0.3)
    bus.add(A.radio(1.2), S["s_commander"] + 0.9, gain=0.25, pan=-0.3)
    bus.add(A.heartbeat(DD["s_commander"], 70, 95), S["s_commander"], gain=0.3)
    # impact
    bus.add(A.electric(0.4), S["s_impact"] + SH.T_IMP - 0.3, gain=0.4)
    bus.add(A.engine(2.0, 1.8), S["s_impact"] + SH.T_IMP, gain=0.7)
    bus.add(A.explosion(1.6), S["s_impact"] + SH.T_IMP + 0.3, gain=1.0)
    bus.add(A.metal_groan(1.2, 0.8), S["s_impact"] + SH.T_IMP + 0.8, gain=0.4, pan=0.3)
    # fireball
    bus.add(A.fire(DD["s_fireball"], 1.4), S["s_fireball"], gain=0.55)
    bus.add(A.rubble(1.5), S["s_fireball"] + 0.3, gain=0.4, pan=-0.3)
    bus.add(A.impact("metal", 0.8), S["s_fireball"] + 0.9, gain=0.4, pan=0.4)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.1, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.camera_flash(), S["s_twist"] + 0.8, gain=0.4)
    bus.add(A.pop(), S["s_twist"] + 1.0, gain=0.35, pan=0.3)
    # reset: the click, the current, the engine
    bus.add(A.tick(0.7), S["s_reset"] + SH.T_TURN + 0.45, gain=0.6, pan=0.4)
    bus.add(A.electric(0.8), S["s_reset"] + SH.T_TURN + 0.5, gain=0.5, pan=0.2)
    bus.add(A.engine(1.2, 1.6), S["s_reset"] + SH.T_TURN + 0.7, gain=0.5)
    # cover: typing, the stamp
    bus.add(A.typewriter(8, 12), S["s_cover"] + 0.0, gain=0.35, pan=-0.3)
    bus.add(A.stamp(), S["s_cover"] + 1.2, gain=0.7)
    bus.add(A.clock(DD["s_cover"], 60), S["s_cover"], gain=0.2, pan=0.3)
    # secret: wind, the counter, a distant creak
    bus.add(A.counter_ticks(1.6, 29), S["s_secret"] + 0.1, gain=0.45, pan=0.2)
    bus.add(A.wind(DD["s_secret"], 0.6), S["s_secret"], gain=0.3, pan=-0.3)
    bus.add(A.creak(0.8, "metal"), S["s_secret"] + 1.8, gain=0.3, pan=0.4)
