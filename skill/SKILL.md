# boofer-studio (living skill, version 1, 2026-12-27)
How to make Boofer videos, learned from what is popular and from our own results. Separate from Diana's own skills (roblox-in-this-town, town-story-director): never edit those. The real copy is this folder; every run reads it before planning and improves it after posting.
Learn technique, never copy: pace, camera moves, acting timing, title shape and structure are fair to learn. A competitor's clips, characters, stories, titles, music, logos or thumbnails are not. No known characters (superheroes, games, films).

## 0. Two rules above everything
**Real animation, never a slideshow.** Diana did not like an earlier long video that came out frame by frame; she wants every video, long ones too, to move like her Shorts. So: every shot is drawn fresh at a true 30 frames a second by the kit's engine, characters act (walk, turn, gesture, blink, react) and something else in the shot moves too. Never use still pictures, panning or zooming over a still, held frames, repeated frames, a lower frame rate, or image slides, not even to save time on a long video. If time runs short, make the story shorter, not the motion poorer. measure.py must say ok for frames per sec, frames alive, longest freeze, own motion and stiff moments.
**The AAA loop.** After the first full render, repeat: measure, look at stills (every shot, plus 6 frames in a row from the three busiest shots to judge motion), read the transcript, then score 1 to 10: hook, story, animation, faces and acting, camera, world and light, voice, sound, captions, ending. Fix the two or three lowest scores, render again only the shots that changed, and check again. Post only when every score is 9 or 10 and measure.py has no unexplained LOOK. Score like a harsh rival, and write the evidence beside each score, never a feeling.
At most five passes. If a pass improves nothing, rebuild that shot in a different way instead of polishing it. If it still falls short at five passes or the slot is near, move it to the next empty slot or do not post, and say which score failed. Never lower the bar to make a time.

## 1. Shorts: targets measured from viral hits (0.2M to 5.6M likes) against weak videos
| What | Target | Weak videos |
|---|---|---|
| Face big and readable | by 1.5 s, best on frame 1 | empty place, dark frame, tiny people |
| Rule | said as if normal in line one, visible with sound off | vague setup |
| Places | few, seen again from new angles; half or more of cuts stay in the same place | new place at almost every cut |
| Shot length | median 1.4 to 2.6 s, one visible change per sentence | static over 3 s |
| Camera | moving 80 to 95% of the time, about half of it in smooth moves of 3 s or more | - |
| Shot sizes | half wide or full with the place and its people, a third medium, 10 to 15% close-ups for the key reaction | one face again and again |
| People | two or more in 40 to 60% of shots, doing what the place is for | dead places, extras cheering at the lens |
| Faces | personality face by default (bored, smug, calm), shock only at turning points | shock all the time |
| Voice | 3.5 to 4.7 words a second, no gap over 0.8 s, median pitch 170 to 213 Hz | flat, slow |
| Colour | one colour world per place, saturation about 0.45 to 0.75 | grey, or everything neon |
| Length | 56 to 180 s, median about 100 s | - |
| Sound | about -14 to -16 LUFS, never silent, an effect on every visible event | - |

## 2. The moves (kit/film5/moves.mjs) - use them instead of inventing new ones each time
- `react(t, delay)` the head snaps first, the body follows about 5 frames later. Bystanders use different delays, never in sync.
- `pop(t, d)` anticipation, move, 15% overshoot, settle. For every big gesture.
- `dance(c, T, style, bpm)` styles bounce, robot, wave, stomp, spin. Dance is popular on both apps. Our own moves, our own music.
- `run`, walking and waving are in Char (gait, wave).
- Camera: `push` (tension, 2 to 4 s, frame shrinks 20 to 35%), `crash` (comic punch-in, 4 frames), `whip` (new place, 8 frames), `orbit` (20 to 60 degrees), `reveal` (pull back 2 to 4 times), `shake` (dies out in half a second). Every move needs a reason.
- Hold 0.6 to 1.5 s after a punchline or reveal.
- Big things read big only when near, with a low camera looking up.
- Show it, then top it: first show exactly what the words say, then push it further than the words.

- Learned from the music box preview: people fill at least a third of the frame height in medium shots; check every camera is not inside or behind a house; paint floors as a sharp texture (2048 px) and keep them off pure white; captions over 13 letters shrink to fit or take two lines, and spelled-out numbers are the usual ones that run off the edge.

## 3. Long videos: what is popular (seen 2026-12-27, last month's most viewed)
| Video | Views | Length | Engine |
|---|---|---|---|
| They messed with the wrong BABY! | 8.6M | 21 min | family in danger, an unstoppable protector, comedy |
| Elemental tsunamis vs doomsday bunker | 7M in 10 days | 21 min | four waves, a 60 second clock, friends building and rebuilding |
| POOR to RICH | 4.3M in 6 days | 15 min | a ladder to climb, a rich rival, a secret owner |
| I animated 46 true stories | 3M in 8 days | 25 min | many stories back to back |
| In This Town compilation | 2.8M | 21 min | many rules back to back |
| Nobody Has Seen My Face | 2.2M in 6 days | 18 min | one mystery, a birthday deadline |
| I faked being a noob | 2.1M in 6 days | 32 min | secretly the strongest, underestimated |
| The Last Guardian | 2.2M | 14 min | born different between two sides |
| The SKY Trials | 1.5M, a first long video | 11.5 min | numbered trials, a dark secret, a cycle that continues |
Five engines to rotate, never two days running: LADDER (level up, zero to top), TRIALS (numbered rounds, each harder), SIEGE (waves plus a clock, build and defend), SECRET (hidden face, power or truth with a deadline), MANY WORLDS (five or six brand-new mini stories with one hidden link; all new footage, since Diana wants nothing reused).
Shape for 10 minutes: 0:00 danger or prize in one line, then a flash of the wildest moment. A visible counter or goal on screen (trial 2 of 5, wave 3, level 7). A new problem every 45 to 75 s. A small group: hero, funny friend, rival. A joke at least once a minute. Midpoint flips what the goal means. The last round breaks the pattern. End on a cost and a question.
Titles: 2 to 7 words, plain and huge ("POOR to RICH" shape), one or two words in capitals. Cover: before and after, or tiny hero against huge threat, faces screaming, bright background.

Animation style that is popular in both (learn it, draw our own): full-body comedy in wide shots, fast pose-to-pose acting with a small overshoot, big readable faces, a camera that travels through real places like a player, crowds with their own business, sudden scale jumps, and a dance or victory move as a payoff.

## 4. After EVERY video (this is how the skill improves)
1. Run `python3 kit/voice/measure.py final.mp4 script.txt` and add its line to skill/LOG.md with the title.
2. Add one line: the best thing, the weakest thing, what to do differently next time.
3. If something broke, add the fix under Known traps in PLAYBOOK.md.
4. The nightly scan studies the day's most popular Shorts AND long videos and adds one technique worth trying to `Try next` below, with its source.
5. It also adds views and watch time beside each line in LOG.md. When three or more videos point the same way, change a target or rule HERE, raise the version, and note the evidence and date in Changes.
6. Never raise a rule from one video. Never let this file pass 200 lines: merge or cut the least useful line first.
7. Honest limits: runs read titles, views, chapters and pictures of competitors, and measure our own files. They cannot watch competitors' videos play. When Diana sends a clip, read it frame by frame and add what it teaches.

## Try next (untested ideas from popular videos; move to a rule or delete after trying)
- A counter on screen for the whole long video (trial 2 of 5, wave 3 of 4). Source: Sky Trials, elemental tsunamis.
- The whole town dances as the danger, not as decoration. Source: @talesbyyoshi, ChekenStories.
- A before and after split on the cover. Source: POOR to RICH.

## Changes
- v1, 2026-12-27: first version, from measured hits, tonight's scan of YouTube and TikTok, and our first nine videos.
