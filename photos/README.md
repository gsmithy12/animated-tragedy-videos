# Photos for the end of the videos

Put a photo here named after the topic (lowercase, hyphens), e.g. `photos/kursk-submarine.jpg`, and optionally `photos/kursk-submarine.txt`:

    caption: The Kursk wreck in dry dock, 2001
    credit: Photo: <source>

The daily runs check this folder FIRST (see claude/real-photos.md in the Animated Facts project). They match a photo to the topic by the KEY WORDS in the filename (e.g. "soyuz-11" matches "Soyuz 11 (1971)", "goiania" matches "Goiânia radiation accident"), not only by an exact slug.
Damage, wreckage and places only: never victims.

Currently here (user-supplied 3 Dec 2026): soyuz-11, alexander-l-kielland, goiania.
Added 24 Dec 2026 (checked by eye: damage, ruins and memorials only, no victims): cyclone-tracy, tay-bridge, iroquois-theatre, iolaire, malpasset-dam, teton-dam, ronan-point, gleno-dam, granville-rail-disaster. Where a .txt says CONFIRM, check the licence on the Commons file page before posting.
To fetch more: find the file name with WebSearch (commons.wikimedia.org), then `SV.commons_file("File name.jpg", path)` downloads it straight from upload.wikimedia.org (works even while the Commons API answers 429).
Also added 24 Dec 2026: quebec-bridge, mary-celeste (a painting: its .txt has `tag: REAL PAINTING`; pass it as PHOTO["tag"] so the label never says REAL PHOTO), de-havilland-comet.
Also added 24 Dec 2026 (evening): quintinshill-rail-disaster, west-gate-bridge (a real photo of the fallen span after the collapse), val-di-stava, erebus-terror-franklin (an 1845 engraving: tag REAL ENGRAVING). No free photo found for the Knox Mine (only a report map) or Huascarán 1962; Lynmouth's only usable photo was skipped (small figures that could be children).
Added 27 Dec 2026 (weekly review; checked by eye: wreckage, damage, a recovered bomb with adult crew, memorials and markers; no victims, no children): air-florida-flight-90, palomares-b52-crash, eastland (the riverside marker), tri-state-tornado, huascaran-avalanche (the mountain itself), east-ohio-gas-explosion (the marker), lynmouth-flood (the memorial hall). Every one says CONFIRM: the Commons file pages and API were unreachable (429 / not found), so check the licence before posting. Still none for the Knox Mine, Cocoanut Grove, Turkish 981, Kursk and Nedelin (the downloads answered 429; candidates: "Cocoanut Grove Memorial.jpg", "Monument DC10 Ermenonville-1.jpg", "Kursk Memorial (18993375164) crop.jpg").
