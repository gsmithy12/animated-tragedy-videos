import severity as SV
import shots as SH

SHOTS = [SH.s_hook, SH.s_map, SH.s_floor, SH.s_cables, SH.s_impact, SH.s_none, SH.s_twist, SH.s_windsor, SH.s_handle,
         SH.s_plate, SH.s_records]
BOUNDS = [0, 2.94, 5.54, 8.26, 10.82, 15.17, 16.62, 20.22, 24.27, 27.35, 29.85, 32.96, 34.94]
CAPS = [(0.0, "A cargo door just tore off a packed airliner."),
        (3.20, "346 people were on board."),
        (5.80, "The floor above it"), (6.90, "collapsed into the hold."),
        (8.52, "It cut the control cables"), (9.60, "to the tail."),
        (11.08, "77 seconds later..."), (13.36, "it slammed into a forest."),
        (15.42, "Nobody survived."),
        (16.87, "The real killer wasn't the door."), (18.77, "It was a missing fix."),
        (20.47, "Two years earlier,"), (21.65, "the same door blew off"), (22.90, "another DC-10."),
        (24.52, "Its handle could close"), (25.70, "while the latches stayed open."),
        (27.60, "A steel plate was ordered"), (28.70, "to stop that."),
        (30.10, "The records said this jet had it."), (32.19, "It didn't."),
        (33.22, "This is where it came down.")]
HILITE = {"tore", "346", "collapsed", "cables", "77", "forest.", "nobody", "missing", "fix.", "same", "open.", "plate", "didn't."}
PLACE = "ERMENONVILLE FOREST, FRANCE · 1974"
BANNER = "TURKISH AIRLINES 981 · 1974"
HOOK = ["THE DOOR", "TORE OFF"]

ATMOS = {"default": "mist", 4: ["ash", "mist"], 5: ["ash", "mist"], 6: "motes", 8: "motes", 9: "motes", 10: "motes",
         11: "mist"}
LOOK = "noir"
MUSIC = "brutal"

IMPACTS = []
CAM_IMPACTS = lambda S: [(S["s_impact"] + SH.T_IMP, 1.0), (S["s_hook"] + SH.T_HOOK, 0.7),
                         (S["s_cables"] + SH.T_SNAP, 0.5), (S["s_windsor"] + SH.T_WIN, 0.5), (S["s_twist"] + 2.0, 0.3)]
WHIPS = {2: 1, 6: -1, 8: 1}

PHOTO = None
END_SHOT = SH.s_end
COVER = dict(title="THE DOOR LOOKED LOCKED", kicker="TURKISH AIRLINES 981 · 1974", stat="346 DEAD", shot="s_hook", at=1.3)
VO = "vo.mp3"


def sound(bus, S, DD, A):
    bus.bed(A.ambience("wind", S["s_impact"]), 0.0, gain=0.14)
    bus.bed(A.ambience("wind", DD["s_impact"] + DD["s_none"]), S["s_impact"], gain=0.12)
    bus.bed(A.ambience("room", S["s_windsor"] - S["s_twist"]), S["s_twist"], gain=0.12)
    bus.bed(A.ambience("wind", DD["s_windsor"]), S["s_windsor"], gain=0.13)
    bus.bed(A.ambience("room", S["s_end"] - S["s_handle"]), S["s_handle"], gain=0.12)
    bus.bed(A.ambience("wind", DD["s_end"] + 3.0), S["s_end"], gain=0.12)
    # hook: jet roar, the door blows, rushing air, metal
    bus.add(A.engine(1.0, 1.3), 0.0, gain=0.45, pan=0.2)
    bus.add(A.metal_snap(), SH.T_HOOK, gain=0.85)
    bus.add(A.wind(1.6, 1.0), SH.T_HOOK + 0.05, gain=0.6, pan=-0.3)
    bus.add(A.metal_groan(1.0, 1.2), SH.T_HOOK + 0.4, gain=0.4, pan=0.3)
    # map: counter
    bus.add(A.counter_ticks(1.3, 24), S["s_map"] + 0.3, gain=0.45, pan=0.2)
    # floor: the decompression roar, the floor buckling
    bus.add(A.wind(DD["s_floor"], 1.0), S["s_floor"], gain=0.45)
    bus.add(A.metal_groan(1.2, 0.8), S["s_floor"] + 0.35, gain=0.55, pan=-0.2)
    bus.add(A.creak(0.6, "metal"), S["s_floor"] + 1.2, gain=0.4, pan=0.3)
    # cables: the snap, sparks, freeze
    bus.add(A.metal_snap(), S["s_cables"] + SH.T_SNAP, gain=0.8)
    bus.add(A.electric(0.6), S["s_cables"] + SH.T_SNAP + 0.05, gain=0.3, pan=0.3)
    bus.add(A.camera_flash(), S["s_cables"] + 1.0, gain=0.35)
    # impact: the dive, the counter, the forest
    bus.add(A.engine(SH.T_IMP, 1.6), S["s_impact"], gain=0.45)
    bus.add(A.counter_ticks(SH.T_IMP, 40), S["s_impact"], gain=0.4, pan=0.2)
    bus.add(A.whoosh("riser"), S["s_impact"] + SH.T_IMP - 1.0, gain=0.4)
    bus.add(A.impact("metal", 1.4), S["s_impact"] + SH.T_IMP, gain=1.0)
    bus.add(A.wood_crack(), S["s_impact"] + SH.T_IMP + 0.05, gain=0.7, pan=-0.3)
    bus.add(A.rubble(1.5), S["s_impact"] + SH.T_IMP + 0.2, gain=0.5, pan=0.3)
    # nobody survived: wind, a creak, fire crackle far off
    bus.add(A.fire(DD["s_none"], 0.4), S["s_none"], gain=0.25, pan=0.4)
    bus.add(A.creak(0.6, "wood"), S["s_none"] + 0.5, gain=0.3, pan=-0.3)
    # twist
    bus.add(A.footsteps(1.6, 1.6, "hard"), S["s_twist"] + 0.2, gain=0.3, pan=-0.3)
    bus.add(A.hit(), S["s_twist"] + 2.0, gain=0.7)
    bus.add(A.sub_drop(), S["s_twist"] + 2.1, gain=0.6)
    # Windsor: jet, the door, the wind
    bus.add(A.engine(SH.T_WIN, 1.2), S["s_windsor"], gain=0.4)
    bus.add(A.metal_snap(), S["s_windsor"] + SH.T_WIN, gain=0.7)
    bus.add(A.wind(1.2, 0.9), S["s_windsor"] + SH.T_WIN + 0.05, gain=0.5, pan=-0.3)
    # handle: the clunk of the handle, the latch rattle, freeze
    bus.add(A.impact("metal", 0.4), S["s_handle"] + 0.9, gain=0.5)
    bus.add(A.creak(0.5, "metal"), S["s_handle"] + 0.4, gain=0.35, pan=0.3)
    bus.add(A.tick(1.2), S["s_handle"] + 2.0, gain=0.4)
    bus.add(A.camera_flash(), S["s_handle"] + 1.8, gain=0.35)
    # plate: it slides in and is bolted
    bus.add(A.whoosh("swish"), S["s_plate"] + 0.4, gain=0.35)
    bus.add(A.impact("metal", 0.3), S["s_plate"] + 1.2, gain=0.45)
    bus.add(A.pop(), S["s_plate"] + 1.25, gain=0.3, pan=0.3)
    # records: the stamp, the reveal
    bus.add(A.stamp(), S["s_records"] + SH.T_STAMP, gain=0.7)
    bus.add(A.typewriter(6, 12), S["s_records"] + 0.0, gain=0.25, pan=-0.3)
    bus.add(A.hit(), S["s_records"] + SH.T_REVEAL, gain=0.65)
    bus.add(A.sub_drop(), S["s_records"] + SH.T_REVEAL + 0.1, gain=0.5)
