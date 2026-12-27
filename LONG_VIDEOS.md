# Long YouTube videos (Diana, 2026-12-27)
- Every long video is ONE brand-new story. NO compilations, no reused footage, sets, characters or stories, not from Shorts either ("don't reuse any videos").
- YouTube only. Horizontal 1920x1080, 30 fps: run the engine WITHOUT VERT. 8 to 10 minutes. One EVERY day (changed 2026-12-27): made from 21:11, posts the next day at 15:00 America/Chicago.
- Everything in PLAYBOOK.md applies (free voice, checks, no approval needed, not made for kids) except what this file changes.
The Quality bar in PLAYBOOK.md applies in full.
REAL ANIMATION, like the Shorts: fully drawn 30 frames a second in the engine, never stills, slides, zooms over a picture or held frames. Diana disliked an earlier long video for exactly that. Render time decides the length: about 5 finished frames a second on 2 cores, so 8 minutes is roughly 50 to 70 minutes of rendering plus fixes. Make it shorter before you make it stiffer.
Pick the engine from section 3 of skill/SKILL.md (LADDER, TRIALS, SIEGE, SECRET, MANY WORLDS), never the same two days running, and follow its shape for long videos.
Story: "In this world" rule in the first 5 seconds, then five or six chapters, each about 90 seconds, each ending on a new question or a worse problem. Two or three characters with a real relationship, a midpoint that changes what the rule means, a twist that pays off the opening, a quiet last scene. About 9,500 to 11,000 characters.
Render in chunks of about 20 seconds in the background, keep each finished chunk, keep the session working, and make the last check on the joined film. Budget about 2 to 3 hours. If it cannot reach 8 minutes with every check passed, do not pad it: finish it as long as the story is good, at 5 minutes or more, and say so.
File: must be under 90 MB, so about 1.2 Mbps video at 8 to 10 minutes (x264 preset slow, two passes) plus 128k audio. Look at dark and fast scenes for blocking; use 1280x720 if 1080p looks blocky.
Publish: `BRANCH=media-long ./publish_media.sh film.mp4 cover.jpg`
Post with Buffer (PLAYBOOK step 8), YouTube channel only: metadata.youtube type regularVideo, categoryId "1", privacy public, madeForKids false. Must be under 15 minutes. Title under 70 characters, a rule or a threat, one capital word, no #shorts. Description: two-line hook, then chapter times starting at 0:00, then #AIvideos #inthistown #Boofer.
Record it in used_stories/stories.md under the word LONG.

Voice and hooks (2026-12-27): Fenrir with emotion tags as in PLAYBOOK step 3, and skill/SKILL.md section 1b applies: open on the problem, talk to the viewer as "you", stay in the one lane, no closing question.
