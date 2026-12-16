# Animated Tragedy engine (the master copy of the code, from 16 Dec 2026)

Daily runs clone this repo and use this folder directly (`export PYTHONPATH=<repo>/engine`), so no code has to be
copied out of the Claude project. Rules for using it: claude/run-sheet.md in the project.

- vidkit.py: the standard pipeline (frames, captions, banner, hook text, look, camera, whips, impact blackout,
  rendering on all cores, photo memorial, cover hold, sound mix, loudnorm, cover check, qa). See its docstring.
- story_template.py: copy to story.py for each video; the run writes only story.py and shots.py.
- studio.py (sets, people, crowds, motion, camera, looks), fx.py (cartoon effects), severity.py (gauges, counters,
  freeze, X-ray, map drop, cover, photo memorial), sfx.py (sound effects, stereo bus, master mix), music.py (scores),
  footage.py (real inserts), qa.py (final check), tts_chatterbox.py / tts_kokoro.py (voice).

Each finished video's story.py, shots.py, script and build.json are kept in stories/YYYY-MM-DD-<slug>/.
Change log: CHANGES.md. Test every change before committing; never break an existing call.
