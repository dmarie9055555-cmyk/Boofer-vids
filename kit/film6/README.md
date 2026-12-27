# film6: the look for LONG videos (from 2026-12-27)
Diana rejected the film5 ink preview: "it look terrible" (characters, movement, places, whole style), then asked for "better background detail and better sfx and afx". film6 replaces it. She has NOT approved film6 yet: the long-video schedule stays off until she says yes.
## Setup (run once per session; nothing here is stored in the repo, all of it is free)
- People: `git clone --depth 1 https://github.com/tonioloewald/dramatis3d /home/claude/dl/ds` (samples/out/*.glb: MakeHuman bodies, clothes, hair, CC0; the skin tone scale is CC BY 4.0, Monk Skin Tone Scale, only if its tones are used; we set our own colours).
- Movement: `git clone --depth 1 https://github.com/IAFahim/humanoid-clips /home/claude/dl/hc` then `node fbx.mjs` in /home/claude/film6 -> clips.json (86 clips by Quaternius, CC0).
- Sounds: `npm pack game-sound-effects sfx-brain-kit media-cut-workbench-sounds-sfx`, unpack to /home/claude/dl/x1, x2, x3 (CC0 recordings).
- Copy kit/film6 to /home/claude/film6; build kit/film4 (build.sh). Paths in the files are absolute.
## Use
person.mjs = real body: play(clip,t), turn(joint, nod, turn, tilt), reach(hand, point), curl(hand,k), onFace(x,y,z), face({unit:0..1}). cast.mjs = cartoon head on a real body (Boofer, sister), hats, glasses. set.mjs = the library. film.mjs = shots on words. mix.py = sound. sheet.sh "0,3" .5 = stills.
## Rules learned
- Every place: two depths of furniture, things ON every surface, separate books/objects, patterned floor, pictures, lamps, plants, something outside the window, and people doing jobs in it.
- Idle clips stand too wide: call legs(). Lean the spine before a hand reaches a table. Aim a hand's wrist about 17 cm short of the face.
- Light from the front for faces (sun y about .62, z .68): light from above throws curl shadows across the eyes.
- Hide big furniture that stands between camera and subject. Hide the pupil while an eyelid is shut.
- Sound: use recordings, start each at its first loud moment, place it on the word, add hall echo, keep effects about half as loud while he speaks, then transcribe the finished mix.
- "Ten Sounds" (both previews) is reserved for Diana: do not post or copy it.
