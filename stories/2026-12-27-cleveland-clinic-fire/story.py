import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_xfilm, SH.s_toll, SH.s_down, SH.s_basement, SH.s_film, SH.s_ignite, SH.s_blast, SH.s_stairs,
         SH.s_twist, SH.s_after]
BOUNDS = [0, 1.73, 3.39, 5.85, 7.09, 10.53, 14.34, 18.07, 22.51, 26.03, 29.03, 33.28, 36.65]
CAPS = [(0.0, "The fire wasn't what killed them."), (1.92, "The X-ray film was."),
        (3.64, "123 people would die."),
        (6.11, "Downstairs,"), (7.26, "old X-ray film sat by a leaking steam pipe."),
        (10.78, "The film was nitrocellulose."), (12.75, "It burns even without air."),
        (14.60, "Then it caught fire..."), (16.29, "and turned to poison gas."),
        (18.33, "Explosions pushed the gas up the pipe shafts,"), (21.15, "into every floor."),
        (22.76, "People ran for the stairwells."), (24.54, "The gas was waiting there."),
        (26.29, "The flames weren't the killer."), (27.75, "The fumes were."),
        (29.29, "After this,"), (30.20, "hospitals everywhere changed how they stored film."),
        (33.53, "Upstairs,"), (34.54, "a clock stopped at 11:30.")]
HILITE = {"x-ray", "123", "nitrocellulose", "poison", "explosions", "fumes", "11:30", "stairwells", "without"}
PLACE = "CLEVELAND, OHIO, USA · 1929"
BANNER = "THE CLEVELAND CLINIC FIRE · 1929"
HOOK = ["NOT THE FIRE", "THE X-RAY FILM"]

ATMOS = {"default": "motes", 0: "ash", 3: "mist", 6: ["embers", ("firelight", {"y": 640})], 7: "mist", 8: "mist",
         9: "mist", 10: "motes", 11: "mist"}
LOOK = "ink"
MUSIC = "dread"

IMPACTS = [(18.07 + SH.T_BL, 0.55)]
CAM_IMPACTS = lambda S: [(S["s_blast"] + SH.T_BL, 1.0), (S["s_hook"] + SH.T_HOOK, 0.7), (S["s_ignite"] + SH.T_IGN + 0.2, 0.3),
                         (S["s_twist"] + 0.1, 0.3)]
WHIPS = {2: 1, 6: -1, 10: 1}

PHOTO = None
END_SHOT = SH.s_end
COVER = dict(title="NOT THE FIRE. THE FILM.", kicker="THE CLEVELAND CLINIC FIRE · 1929", stat="123 DEAD", shot="s_hook", at=2.0)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("city", DD["s_hook"]), 0.0, gain=0.12)
    bus.bed(A.ambience("room", S["s_ignite"] - S["s_xfilm"]), S["s_xfilm"], gain=0.12)
    bus.bed(A.ambience("fire", DD["s_ignite"]), S["s_ignite"], gain=0.14)
    bus.bed(A.ambience("room", S["s_end"] + DD["s_end"] - S["s_blast"]), S["s_blast"], gain=0.12)
    # hook: the blast through the skylight, glass, the fumes
    bus.add(A.explosion(0.8), SH.T_HOOK, gain=0.8, pan=0.1, dist=0.3)
    bus.add(A.glass(), SH.T_HOOK + 0.05, gain=0.6, pan=-0.2)
    bus.add(A.gas_hiss(1.0), SH.T_HOOK + 0.3, gain=0.3)
    # xfilm: hum of the lightbox, fumes
    bus.add(A.electric(DD["s_xfilm"]), S["s_xfilm"], gain=0.2)
    bus.add(A.gas_hiss(DD["s_xfilm"]), S["s_xfilm"], gain=0.25, pan=0.3)
    # toll: footsteps, counter, murmuring
    bus.add(A.footsteps(DD["s_toll"], 1.8, "hard"), S["s_toll"], gain=0.35, pan=-0.3)
    bus.add(A.counter_ticks(1.2, 25), S["s_toll"] + 0.2, gain=0.45, pan=0.2)
    bus.add(A.crowd(DD["s_toll"]), S["s_toll"], gain=0.15)
    # down: scan sweep, alarm-ish riser
    bus.add(A.whoosh("riser"), S["s_down"], gain=0.35)
    bus.add(A.tick(0.8), S["s_down"] + 0.5, gain=0.3)
    # basement: steam hiss, drip, pipe creak
    bus.add(A.steam(DD["s_basement"]), S["s_basement"], gain=0.4, pan=0.3)
    bus.add(A.creak(0.8, "metal"), S["s_basement"] + 0.6, gain=0.3, pan=-0.2)
    bus.add(A.drip(), S["s_basement"] + 1.8, gain=0.3, pan=0.4)
    # film: the flame under the jar
    bus.add(A.fire(DD["s_film"]), S["s_film"] + 0.3, gain=0.35)
    bus.add(A.pop(), S["s_film"] + 0.3, gain=0.3)
    bus.add(A.gas_hiss(2.0), S["s_film"] + 1.0, gain=0.2, pan=-0.2)
    # ignite: whoomph, fire, running feet, gas
    bus.add(A.fire(DD["s_ignite"]), S["s_ignite"] + SH.T_IGN, gain=0.55)
    bus.add(A.whoosh("riser"), S["s_ignite"] + SH.T_IGN, gain=0.4)
    bus.add(A.footsteps(1.4, 4.0, "hard"), S["s_ignite"], gain=0.4, pan=-0.4)
    bus.add(A.gas_hiss(2.5), S["s_ignite"] + 1.0, gain=0.35, pan=0.3)
    # blast: explosion, rumble up the shafts, glass
    bus.add(A.explosion(1.5), S["s_blast"] + SH.T_BL, gain=1.0)
    bus.add(A.rubble(1.5), S["s_blast"] + SH.T_BL + 0.2, gain=0.5, pan=-0.2)
    bus.add(A.gas_hiss(3.0), S["s_blast"] + SH.T_BL + 0.6, gain=0.4, pan=0.2)
    bus.add(A.glass(), S["s_blast"] + SH.T_BL + 1.2, gain=0.4, pan=0.4)
    # stairs: running feet, crowd panic, coughing breath, the gas
    bus.add(A.footsteps(1.6, 4.5, "hard"), S["s_stairs"], gain=0.5, pan=-0.3)
    bus.add(A.crowd(2.0), S["s_stairs"] + 0.2, gain=0.3)
    bus.add(A.gas_hiss(2.0), S["s_stairs"] + SH.T_GAS, gain=0.45)
    bus.add(A.heartbeat(1.6), S["s_stairs"] + SH.T_GAS, gain=0.4)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.1, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.camera_flash(), S["s_twist"] + 0.25, gain=0.35)
    # after: footsteps, a vault door closing
    bus.add(A.footsteps(DD["s_after"], 1.8, "hard"), S["s_after"], gain=0.35, pan=-0.2)
    bus.add(A.impact("metal", 0.5), S["s_after"] + 1.8, gain=0.4, pan=0.4)
    bus.add(A.stamp(), S["s_after"] + 0.6, gain=0.25)
    # end: the clock, stopped
    bus.add(A.clock(1.2), S["s_end"], gain=0.4)
    bus.add(A.sub_drop(), S["s_end"] + 1.2, gain=0.3)
