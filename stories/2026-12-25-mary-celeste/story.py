import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_empty, SH.s_stakes, SH.s_galley, SH.s_hold, SH.s_boat, SH.s_gone, SH.s_twist, SH.s_pump,
         SH.s_doubt, SH.s_flee, SH.s_drift]
BOUNDS = [0, 2.0, 3.43, 6.30, 9.53, 13.12, 15.62, 18.77, 20.91, 24.37, 27.64, 31.25, 34.31, 37.87]
CAPS = [(0.0, "Sailors boarded a drifting ship."), (2.18, "Nobody was aboard."),
        (3.69, "Ten people had vanished"), (4.90, "in the open Atlantic."),
        (6.56, "Six months of food and water,"), (8.59, "untouched."),
        (9.78, "1,701 barrels"), (11.30, "of alcohol in the hold."),
        (13.38, "The only lifeboat was gone..."), (16.00, "and so was everyone."),
        (19.02, "But the ship was never sinking."),
        (21.16, "One pump lay in pieces,"), (22.81, "a sounding rod beside it."),
        (24.62, "Her captain likely couldn't tell"), (26.00, "how much water she held."),
        (27.89, "He feared she was going down..."), (30.12, "and they fled."),
        (31.50, "The ship sailed on for over a week"), (33.10, "without them."),
        (34.57, "This is her, years earlier,"), (36.44, "under another name.")]
HILITE = {"nobody", "ten", "1,701", "alcohol", "lifeboat", "everyone", "never", "pump", "sounding", "fled", "six"}
PLACE = "ATLANTIC OCEAN, NEAR THE AZORES · 1872"
BANNER = "THE MARY CELESTE · 1872"
HOOK = ["NOBODY WAS", "ABOARD"]

ATMOS = {"default": "mist", 3: "motes", 11: "motes"}
LOOK = "noir"
MUSIC = "dread"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_boat"] + SH.T_HIT, 1.0), (S["s_twist"] + 0.1, 0.4), (S["s_hook"] + 1.2, 0.3)]
WHIPS = {3: 1, 7: -1, 11: 1}

PHOTO = dict(path="photos/mary-celeste.jpg",
             caption="The Mary Celeste, then named Amazon, entering Marseille in 1861",
             credit="Painting: possibly Honoré Pellegrin, 1861 / Wikimedia Commons / public domain",
             tag="REAL PAINTING",
             lines=("In memory of", "the ten people", "who were never found"),
             date_line="Atlantic Ocean, near the Azores · 1872")
COVER = dict(title="NOBODY WAS ABOARD", kicker="THE MARY CELESTE · 1872", stat="10 VANISHED", shot="s_hook", at=0.6)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("sea", S["s_galley"]), 0.0, gain=0.13)
    bus.bed(A.ambience("room", DD["s_galley"]), S["s_galley"], gain=0.12)
    bus.bed(A.ambience("sea", S["s_drift"] - S["s_hold"]), S["s_hold"], gain=0.13)
    bus.bed(A.ambience("room", S["s_photo"] - S["s_drift"]), S["s_drift"], gain=0.12)
    # hook: oars, the hull creaking, the torn sail flogging
    bus.add(A.splash(0.25), 0.15, gain=0.35, pan=-0.4)
    bus.add(A.splash(0.25), 0.95, gain=0.3, pan=-0.4)
    bus.add(A.creak(1.0, "wood"), 0.3, gain=0.5, pan=0.2)
    bus.add(A.wind(2.0, 0.7), 0.0, gain=0.35, pan=0.4)
    # empty deck: footsteps, then silence and a creak
    bus.add(A.wind(1.4, 0.5), S["s_empty"] + 0.0, gain=0.35, pan=0.3)
    bus.add(A.creak(0.8, "wood"), S["s_empty"] + 0.8, gain=0.45, pan=-0.3)
    bus.add(A.hit(), S["s_empty"] + 0.85, gain=0.35)
    # stakes: the counter, the wind across the empty deck
    bus.add(A.counter_ticks(0.9, 10), S["s_stakes"] + 0.1, gain=0.45, pan=0.2)
    bus.add(A.wind(2.5, 0.6), S["s_stakes"] + 0.3, gain=0.35, pan=-0.4)
    bus.add(A.creak(0.8, "wood"), S["s_stakes"] + 1.6, gain=0.35, pan=0.3)
    # galley: the lantern creaking on its hook, the counter
    bus.add(A.creak(0.6, "wood"), S["s_galley"] + 0.3, gain=0.4, pan=0.4)
    bus.add(A.counter_ticks(0.6, 6), S["s_galley"] + 0.2, gain=0.45, pan=0.2)
    bus.add(A.creak(0.6, "wood"), S["s_galley"] + 2.0, gain=0.35, pan=0.4)
    # hold: the X-ray sweep, barrels counting up, liquid sloshing
    bus.add(A.whoosh("riser"), S["s_hold"] + 0.0, gain=0.4)
    bus.add(A.counter_ticks(1.4, 30), S["s_hold"] + 0.3, gain=0.4, pan=0.2)
    bus.add(A.water_rush(1.6, 0.3), S["s_hold"] + 1.2, gain=0.3, pan=-0.3)
    bus.add(A.pop(), S["s_hold"] + 1.7, gain=0.3, pan=0.3)
    # boat: the slack ropes, the sea breaking over the rail
    bus.add(A.creak(1.2, "wood"), S["s_boat"] + 0.2, gain=0.45, pan=0.5)
    bus.add(A.wave_crash(1.0), S["s_boat"] + SH.T_HIT, gain=0.9, pan=0.3)
    bus.add(A.splash(0.8), S["s_boat"] + SH.T_HIT + 0.15, gain=0.6, pan=-0.5)
    bus.add(A.stamp(), S["s_boat"] + 2.1, gain=0.4)
    # gone: the empty ship, wind and creaks
    bus.add(A.wind(3.0, 0.8), S["s_gone"] + 0.0, gain=0.4, pan=0.3)
    bus.add(A.creak(1.0, "wood"), S["s_gone"] + 0.8, gain=0.45, pan=-0.2)
    bus.add(A.wave_crash(0.5), S["s_gone"] + 2.0, gain=0.35, pan=0.4)
    # twist
    bus.add(A.hit(), S["s_twist"] + 0.1, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 0.3, gain=0.6)
    bus.add(A.tick(), S["s_twist"] + 0.6, gain=0.4, pan=0.2)
    # pump: the freeze, the parts on the deck
    bus.add(A.camera_flash(), S["s_pump"] + 0.6, gain=0.4)
    bus.add(A.pop(), S["s_pump"] + 0.8, gain=0.35, pan=0.3)
    bus.add(A.pop(), S["s_pump"] + 1.6, gain=0.35, pan=-0.3)
    # doubt: water sloshing below, the captain's heartbeat
    bus.add(A.water_rush(2.5, 0.4), S["s_doubt"] + 0.2, gain=0.35, pan=-0.3)
    bus.add(A.heartbeat(3.0, 80, 110), S["s_doubt"] + 0.1, gain=0.4)
    bus.add(A.creak(0.8, "wood"), S["s_doubt"] + 1.4, gain=0.4, pan=0.4)
    # flee: oars, the boat pulling away into the mist
    for k in range(4):
        bus.add(A.splash(0.25), S["s_flee"] + 0.3 + k * 0.6, gain=0.3, pan=-0.3)
    bus.add(A.wind(3.0, 0.5), S["s_flee"] + 1.0, gain=0.35, pan=0.3)
    bus.add(A.creak(0.8, "wood"), S["s_flee"] + 2.4, gain=0.35, pan=0.4)
    # drift: the cabin, the ship rolling
    bus.add(A.creak(1.0, "wood"), S["s_drift"] + 0.2, gain=0.45, pan=-0.3)
    bus.add(A.clock(2.6, 60), S["s_drift"] + 0.3, gain=0.25, pan=0.3)
    bus.add(A.creak(0.8, "wood"), S["s_drift"] + 1.9, gain=0.4, pan=0.3)
