# Running boofervids (TikTok) and the YouTube channel

Owner's decisions (2026-12-23)
- Two videos a day. TikTok 10:00 and 18:00, YouTube 10:00 and 16:00, America/Chicago. Re-check getBestTimeToPostByNetwork weekly.
- Post without asking for approval. Not made for kids (madeForKids false). Every story incredibly different.
- If a video fails any check below, do not post it. Skip the slot and tell the owner why. Never post filler or a repeat.

Each video
1. `bash setup.sh`. Read kit/TOWN_STORY_DIRECTOR.md, used_stories/stories.md and the posts already scheduled in Metricool (stop if this slot is filled).
2. Script. Owner's prompt: "make me a in this world video with a giant villain or giant outstanding character".
   If used_stories/next_ideas.md has owner requests with STATUS: OPEN, the first open one replaces this prompt for that video (one request per run).
   Starts "In this world". One rule, one break, two escalations, a reveal that pays off the opening. About 2,500 characters, spoken length under 2:50 (YouTube Short limit is 3:00).
   Must differ from EVERY used story in all of: giant's body and nature, world and setting, rule, hero, reason for the rule, twist, ending, colour palette and opening shot. If it can be described as an earlier story with parts swapped, start again. Original characters only.
3. Voice: ElevenLabs, voice Adam (voice_id bfGb7JTLUnZebZRiFYyq, model eleven_v4), auto-tagged. Check credits first with account_get_usage; stop and tell the owner if they will not cover it. ElevenLabs is for the voice only.
4. Word times: 16 kHz mono v16.wav, then kit asr/long.py.
5. Build new sets, giant, cast and shots for THIS story. kit/film5 and kit/work5 hold the engine and one finished example (Not My Child): reuse the engine, never its giant, town, shots or music. Vertical needs VERT=1.
6. Check: stills of every shot (nothing blocking faces, camera not inside objects), single-frame jump scan inside shots, captions clear of faces and of the lowest part of the screen, frame count and duration, about -14 LUFS, speech check of the final mix against the script.
   Known traps: light rays must ramp as the sun leaves view; looping clouds must fade before they wrap; poses must ease, never switch.
7. Encode 1080x1920, 30 fps, H.264 + AAC, yuv420p, faststart, about 3.6 Mbps so the file is under 90 MB. Run `./publish_media.sh file.mp4` (pushes to the `media` branch) and confirm the printed link returns 200. GitHub releases are not permitted from Claude sessions; do not use them.
8. Metricool createScheduledPost, brand 9208443, media = that link, autoPublish true, draft false. One call per network, because the evening times differ.
   TikTok: tiktokData {title (required), privacyOption PUBLIC_TO_EVERYONE, isAigc true}.
   YouTube: youtubeData {title, type short, privacy public, madeForKids false, category FILM_ANIMATION}.
   Metricool copies the file to its own storage (media in the reply starts with static.metricool.com). Check that, then confirm both with getScheduledPosts.
9. Add the story to used_stories/stories.md, commit and push to main.

Slots: the run that starts about 03:41 makes the 10:00 video (both networks). The run that starts about 11:41 makes the YouTube 16:00 / TikTok 18:00 video.
If the slot time has passed when the video is ready, use the next strong hour the same day (up to 20:00). Later than that, keep it for the next day's 10:00 and say so.
Before starting, check getScheduledPosts so that a slot never gets two videos. Ignore the item titled TEST DRAFT.

Tested 2026-12-23: voice download from elevenlabsusercontent.com, setup.sh from empty, push to this repository, Metricool importing from the media branch. Not yet tested: a whole unattended run, and a live publish.

Time and size: aim for 1:45 to 2:20 of narration. Rendering takes roughly 25 minutes on 2 cores. Render in chunks in the background and keep the session working until it is done.
   More traps (2026-12-26): set the moving group's position BEFORE the shot function runs, or anything placed with world() is wrong on the first frame of a shot or render chunk. Keep trees and tall grass out of the places where people act. The voice can run over 3:00: shorten the gaps and use a tempo of up to 1.06 instead of buying a second take.
