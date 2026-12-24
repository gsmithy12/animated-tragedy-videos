"""story.py: the settings for ONE video (copy this file to story.py next to your shots.py and fill it in).
vidkit.py reads it and does the rest (see vidkit.py). Times are in seconds from the start of the voiceover.
Everything marked (optional) can be left out."""
import severity as SV
import shots as SH                                   # your scene functions s_xxx(t, D) for this story

# --- shots and timing (from `python3 vidkit.py pauses vo.mp3`: cut in the middle of a pause) ---------------------
SHOTS = [SH.s_hook, SH.s_map, SH.s_stakes, SH.s_impact, SH.s_twist, SH.s_toll]   # in script order; the photo shot is added by vidkit
BOUNDS = [0, 4.2, 6.1, 10.4, 16.9, 23.0, 30.5, 34.8]  # one more than SHOTS, PLUS the end of the photo shot (= end of the voice)
CAPS = [(0.0, "First phrase..."), (2.9, "second phrase.")]                        # (start time, text) phrase by phrase
HILITE = {"exploded", "2,000"}                       # words shown in yellow (lower case, keep commas inside numbers)
PLACE = "MISSISSIPPI RIVER, USA · 1865"                # map experiment "none": drop SH.s_map from SHOTS and this tag shows on shot 2 instead
BANNER = "THE SULTANA · 1865"                        # the title banner (hidden on the hook, map and photo shots)
HOOK = ["THEIR BOAT", "EXPLODED"]                    # the first-second on-screen hook text, 2 lines, 3-6 words in all

# --- experiments and style (from the coin flips) --------------------------------------------------------------------
ATMOS = {"default": "mist", 0: ["embers", "mist"]}   # living air (atmos.py): rain snow embers ash motes mist storm; str or {shot: spec}
LOOK = "clean"                                       # clean | noir | ink
MUSIC = "brutal"                                     # dread (invisible/creeping) | brutal (violent forces) | lament (slow human tragedy)

# --- impacts ---------------------------------------------------------------------------------------------------------
IMPACTS = [(19.05, 0.55)]                            # ONLY for a real explosion: [(t, hold 0.5-0.8)] -> flash, black, ring. Else []
CAM_IMPACTS = lambda S: [(S["s_impact"] + 2.17, 1.0),   # camera shakes: (time, power 0-1); the main moment at 1.0
                         (S["s_hook"] + 3.75, 0.7)]
MUSIC_PEAK = None                                    # (optional) where the music builds to when IMPACTS is empty (default: the power-1.0 shake)

# --- transitions and layout (optional) -------------------------------------------------------------------------------
WHIPS = {2: 1, 4: -1}                                # cuts (index of the shot starting there) that whip-pan, direction 1 / -1
# NO_BANNER = {0, 1, 6}; LOOK_SKIP = {1}; CAPTION_Y = {1: 1180}; CAP_END = 33.3; HOOK_Y = 470; NO_WHOOSH = {3}

# --- the ending -------------------------------------------------------------------------------------------------------
PHOTO = dict(path="photos/sultana.jpg",
             caption="The overcrowded Sultana at Helena, Arkansas, the day before the explosion, 1865",
             credit="Photo: T. W. Bankes / Library of Congress / public domain",
             lines=("In memory of", "more than 1,100 people", "who lost their lives"),
             date_line="Mississippi River, near Memphis · 27 April 1865")
# With no real photo: PHOTO = None and END_SHOT = SH.s_end (the drawn aftermath with the memorial lines)
COVER = dict(title="THEIR BOAT EXPLODED", kicker="THE SULTANA · 1865", stat="1,100+ DEAD", shot="s_impact", at=0.7)
VO = "vo.mp3"


# --- sound effects: vidkit adds a whoosh on every cut and mixes music + effects + voice at the right levels ----------
def sound(bus, S, DD, A):
    """2-4 effects per shot, synced to what happens on screen; a quiet ambience bed under every shot (see sfx.py)."""
    bus.bed(A.ambience("sea", S["s_photo"]), 0.0, gain=0.12)
    bus.add(A.explosion(1.0), S["s_hook"] + 3.75, gain=0.85, pan=-0.2, dist=0.2)
    bus.add(A.counter_ticks(1.1, 18), S["s_stakes"] + 1.8, gain=0.45, pan=0.4)
    bus.add(A.explosion(1.6), S["s_impact"] + 2.17, gain=1.0)
    bus.add(A.hit(), S["s_twist"] + 0.25, gain=0.7)
