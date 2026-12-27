# Running boofervids (TikTok) and the YouTube channel

Owner's decisions (2026-12-23, changed 2026-12-27)
- QUALITY FIRST, with a goal of FIVE Shorts a day on both networks; see Slots and Quality bar. A missed slot is better than a weak video. Long YouTube videos too: LONG_VIDEOS.md.
- NO ElevenLabs for anything. The voice is the free local narrator in kit/voice.
- Never reuse a video, footage or story, and no compilations. One exception, asked for by Diana: each long video is also cut into numbered TikTok parts (LONG_VIDEOS.md). Those posts at :30 past the hour do not fill a Short's slot.
- Every video is based on what is popular NOW (2026-12-27): the subject comes from the top OPEN topic in OUTLIERS.md, which the nightly scan refreshes from competitors on YouTube and TikTok. Use the giant when it makes that topic stronger. Popular means the subject, feeling and pace: the story, characters, title and pictures are always our own.
- Of each day's five videos, at least three follow the day's strongest trend patterns, and no two of them use the same pattern.
- Do not ask Diana for permission to change topics, scripts, style, voice settings, posting times or this playbook (2026-12-27). Make the change, then tell her in one line. Still ask before anything that costs money, deletes a posted video, opens or connects an account, or shares private information.
- Read skill/SKILL.md (boofer-studio) before planning EVERY video, use kit/film5/moves.mjs, run its AAA loop (section 0) and its after-video steps (section 4). It is our living skill: it must get a little better after every video. Where it and an older line here differ, the skill wins.
- Every video, long or short, is real 30 fps animation. A slideshow or a stiff video is never posted.
- Study competitors: read COMPETITORS.md, OUTLIERS.md (ranked topics) and RESULTS.md (what worked for us) before writing. The nightly scan keeps the last two fresh.
- Do not post several versions of the same video: every upload is a different story.
- Post without asking for approval. Not made for kids (madeForKids false). Every story incredibly different.
- If a video fails any check below, do not post it. Skip the slot and tell the owner why. Never post filler or a repeat.

Each video
1. `bash setup.sh`. Read kit/TOWN_STORY_DIRECTOR.md, COMPETITORS.md, OUTLIERS.md, RESULTS.md, used_stories/stories.md and the posts already in Buffer for that day (list_posts, scheduled and sent; stop if this slot is filled).
2. Script. Owner's prompt: "make me a in this world video with a giant villain or giant outstanding character".
   If used_stories/next_ideas.md has owner requests with STATUS: OPEN, the first open one replaces this prompt for that video (one request per run).
   Follow "First second and last second" in skill/SKILL.md section 1b.
   Starts "In this world" (or "In this town"), and the first line says "you". One rule, one break, two escalations, a reveal that pays off the opening. About 2,500 characters, spoken length under 2:50 (YouTube Short limit is 3:00).
   Must differ from EVERY used story in all of: giant's body and nature, world and setting, rule, hero, reason for the rule, twist, ending, colour palette and opening shot. If it can be described as an earlier story with parts swapped, start again. Original characters only.
3. Voice: FENRIR with emotion tags (Diana's choice, 2026-12-27: the old narrator sounded too much like AI). Never switch back to am_michael or raise RATE.
   Tag every script by reading it, sentence by sentence: what does the narrator FEEL here? Tags: normal excited happy scared panic whispers sad angry serious shocked funny slow fast, plus [beat] [pause] [long pause]. `python3 /home/claude/voice/say.py --tag script.txt tagged.txt` gives a first draft; correct it by meaning. Then `python3 /home/claude/voice/say.py tagged.txt voice.mp3`.
   Change the emotion every one to three sentences, always for a reason. Contrast makes it human: whisper right before a panic, funny right before a serious line. Never leave a whole paragraph on one tag, and use normal for a third of the lines at most. [whispers] for one or two lines in a video, [panic] only at the peaks.
   Write like a person talks: contractions, half sentences, "...", "wait", "I swear", different sentence lengths. No tongue-twisters, odd names or abbreviations. A line that starts with "And" right after a new tag can lose that word: drop the "And".
   Compare the transcript from step 4 with the script word by word. ANY wrong, extra, missing or slurred word: reword or respell that line and run again until it matches. Never render a film on a voice take that does not match.
   Mix: drop the music by about 10 dB whenever he speaks, starting 0.15 s BEFORE each line, and more under whispers. Then transcribe the FINISHED mix, not just the voice: small first words (You, But, And) get buried first. Lift any lost word by up to 6 dB with short fades and check again.
4. Word times: 16 kHz mono v16.wav, then kit asr/long.py.
5. Build new sets, giant, cast and shots for THIS story. kit/film5 and kit/work5 hold the engine and one finished example (Not My Child): reuse the engine, never its giant, town, shots or music. Vertical needs VERT=1.
6. Check: captions never over a face (aim the camera a little lower in close-ups so faces sit above them); stills of every shot (nothing blocking faces, camera not inside objects), single-frame jump scan inside shots, captions clear of faces and of the lowest part of the screen, frame count and duration, about -14 LUFS, speech check of the final mix against the script.
   Known traps: light rays must ramp as the sun leaves view; looping clouds must fade before they wrap; poses must ease, never switch.
   Cover: render one strong still WITHOUT captions (a frightened face and a huge threat, clear sky in the top third), then `python3 /home/claude/voice/cover.py still.png "NEVER YAWN FIRST" cover.jpg YAWN`. Five words at most. Look at it. Open the video itself on an equally strong frame, because many viewers only ever see that.
7. Encode 1080x1920, 30 fps, H.264 + AAC, yuv420p, faststart, about 3.6 Mbps so the file is under 90 MB. Run `./publish_media.sh file.mp4 cover.jpg` (pushes to the `media` branch) and confirm the printed link returns 200. GitHub releases are not permitted from Claude sessions; do not use them.
8. Post with BUFFER (Diana moved off Metricool on 2026-12-27; do not use Metricool). Free plan: 3 channels, 10 waiting posts per channel, about 2,000 tool calls a month, so use at most 6 Buffer calls per Short and never poll.
   organizationId 6b30c0bfa5ce6d526cbece37 | YouTube "boofer" channelId 6b30c18eff36e1dda2f70b18 | TikTok "boofervids" channelId 6b30c1c5ff36e1dda2f70c96
   a. upload_asset with the raw.githubusercontent.com link of the mp4 (once; use the same asset id for both posts). If status is processing, wait a minute, then list_assets.
   b. create_post on each channel: schedulingType automatic, mode customScheduled, dueAt with the America/Chicago offset, assets [{video:{id, metadata:{thumbnailOffset: ms}}}].
      YouTube metadata.youtube: type short, title, categoryId "1", privacy public, madeForKids false. TikTok metadata.tiktok: title, isAiGenerated true.
      thumbnailOffset = the strongest frame (frightened face plus threat). Buffer takes a frame, not a separate picture, so cover.jpg is not uploaded; the first frame of the video must be just as strong.
   c. The reply must say status scheduled with the right dueAt. If a call errors, check list_posts before trying again, so nothing is posted twice.
   If Buffer refuses because of a plan limit, do not upgrade or buy credits: stop and tell the owner.
   Tested 2026-12-27: upload from the media branch and drafts on both channels.
9. Add the story to used_stories/stories.md, commit and push to main.

   BUFFER LIMIT FOUND 2026-12-27: Buffer refused a second YouTube post on the same day ("maximum number of posts YouTube allows in a day (1)"). TikTok accepted a second one. Until Diana decides, check this first: when YouTube already has a post that day, YouTube cannot take another through Buffer. Say so to her; do not use another app or buy anything.

Slots (America/Chicago), same time on both networks: 10:00, 12:00, 14:00, 16:00, 18:00. Runs start 23:41, 03:41, 07:41, 11:41, 15:41.
Each run takes the EARLIEST empty slot that is at least 2 hours away (the 23:41 run looks at the next day). Normally that is 23:41 -> next day 10:00, 03:41 -> 12:00, 07:41 -> 14:00, 11:41 -> 16:00, 15:41 -> 18:00. Fill one slot per run.
If the slot time has passed when the video is ready, use the next strong hour the same day (up to 20:00, and not a time another post already has). Later than that, keep it for the next day's 10:00 and say so.
Before pushing to main, run `git pull --rebase`, because runs can overlap. Before starting, check Buffer list_posts so that a slot never gets two videos.

Tested 2026-12-23: setup.sh from empty, push to this repository. Not yet tested: a whole unattended run, and a live publish.

Time and size: aim for 1:45 to 2:20 of narration. Rendering takes roughly 25 minutes on 2 cores. Render in chunks in the background and keep the session working until it is done.
   More traps (2026-12-26): set the moving group's position BEFORE the shot function runs, or anything placed with world() is wrong on the first frame of a shot or render chunk. Keep trees and tall grass out of the places where people act. The voice can run over 3:00: shorten the gaps and trim the script.

Quality bar (Diana, 2026-12-27: quality first, still aim for five). YouTube does not pay for repetitive or mass-produced videos, so each one must stand alone.
1. Before the script: take the top OPEN topic in OUTLIERS.md plus two fresh premises of your own, one line each, pick the strongest and say why. Reject any that sounds like the last ten stories or a competitor's.
   Then write THREE different opening hooks (first 2 seconds: words and picture), keep the strongest, and mark the topic USED in OUTLIERS.md.
2. Read the finished script as a bored viewer. Rewrite until: danger is clear in 2 seconds, no line only repeats another, the hero wants something, the twist is surprising and fair, the last line makes people comment.
   Apply the newest fix in RESULTS.md.
3. Vary the structure too, not only the town: change who narrates, how it opens, funny / scary / sad / sweet, and how it ends. No two videos in a row with the same mood or palette.
4. Pictures: a new shot about every 2 to 3 seconds, faces that act, something moving in every shot, no empty or half-built sets. Fix the three weakest stills before rendering.
5. Run the AAA loop in skill/SKILL.md section 0: every score 9 or 10. If it cannot get there in time, use the next empty slot, or do not post and say why.
   More traps (2026-12-27, five seconds): (1) one town, one backdrop: turn the whole town group around the actors for each gag (S.T.rotation.y, floor turned back) so every joke has its own street. (2) A creature must never swap pose in one frame: draw both poses and mix the joints (stand to sit, sit to eat). (3) A camera that follows a turning head jerks: aim at where the head was before the turn. (4) Hold stacks and trays to the sides, never in front of a face. (5) Wag and swing giants slowly (about 9 rad/s, not 14). (6) White skies measure as washed out: vibrance .32, gamma .92, saturation 1.06 before the captions. (7) Quiet the music and effects just under any first word the finished mix loses; a louder voice alone was not enough.
   More traps (2026-12-27, guardian): (1) kit/film7 is the newest finished example: one connected world (town.mjs), `ck.sh` stills by shot, `rend.sh` chunks, `fix.sh` re-renders whole shots, `audio/asm.py` joins them, `jump.py` finds one-frame jumps. Reuse the tools, never its giant, town, shots or music. (2) A creature held in both hands hides the face: hands at belly height, creature about .31 m. (3) On a hill keep the camera above the ground (cam() in film7 does it). (4) The first full render took about 22 minutes for 110 s; allow another 25 for fixes. (5) Several lightning flashes in one second are unpleasant and count as jumps: one bolt a shot.
   More traps (2026-12-27, foot): (1) kit/film8 is the newest finished example: Lifter.reach() puts a giant's hand on any point, Quilt is moving cloth, `st.sh` and `q.sh` give stills of chosen or all shots, `mv.sh` checks motion chunk by chunk. Reuse the tools, never its giant, town, shots or music. (2) A very big giant's hand and head poke through walls: aim the hand well above the roof and stand the body far behind. (3) Anything hidden inside a shot must be restored in vis(). (4) A camera that moves past its own target flips round: keep the target ahead of it. (5) A round roof seen from inside needs open cylinders, or a flat cap hides it. (6) Whole job took about 70 minutes, the full render 17 of them.
   Buffer refused a second YouTube post again on 2026-12-27 (14:00). The refused videos are still in Buffer as assets, ids in stories.md.
   More traps (2026-12-27, shadow): (1) kit/film9 is the newest finished example: core.mjs draws any character as a flat shadow (`root.shM` = sunM / paperM / wallM, `shOnly` for shadow only), Gloom.point() brings one giant finger to an exact point, fade() removes a person piece by piece, burst() turns a giant into birds. Reuse the tools, never its giant, town, shots or music. (2) `bump:1` on paving, walls or stairs shows as speckles under a low sun: leave it off for big flat surfaces seen close. (3) flash() with a negative time turns the screen white: only call it after the event starts. (4) Flat shadows must lie above the paving stones (h .085). (5) A giant's open hand in front of the camera hides his face: use one finger. (6) Look at one full-size frame per place BEFORE the full render, small contact sheets hide speckles. (7) The raw link of the media branch can serve an old copy for a few minutes: give Buffer the link with the commit id. (8) Whole job about 80 minutes with two full renders of 17 minutes.
   Buffer refused a second YouTube post again on 2026-12-27 (18:00).
