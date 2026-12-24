# Running boofervids (TikTok) and the YouTube channel

Owner's decisions (2026-12-23)
- Two videos a day. TikTok 10:00 and 18:00, YouTube 10:00 and 16:00, America/Chicago. Re-check getBestTimeToPostByNetwork weekly.
- Post without asking for approval. Not made for kids (madeForKids false). Every story incredibly different.
- If a video fails any check below, do not post it. Skip the slot and tell the owner why. Never post filler or a repeat.

Each video
1. `bash setup.sh`. Read kit/TOWN_STORY_DIRECTOR.md, used_stories/stories.md and the posts already scheduled in Metricool (stop if this slot is filled).
2. Script. Owner's prompt: "make me a in this world video with a giant villain or giant outstanding character".
   Starts "In this world". One rule, one break, two escalations, a reveal that pays off the opening. About 2,500 characters, spoken length under 2:50 (YouTube Short limit is 3:00).
   Must differ from EVERY used story in all of: giant's body and nature, world and setting, rule, hero, reason for the rule, twist, ending, colour palette and opening shot. If it can be described as an earlier story with parts swapped, start again. Original characters only.
3. Voice: ElevenLabs, voice Adam (voice_id bfGb7JTLUnZebZRiFYyq, model eleven_v4), auto-tagged. Check credits first with account_get_usage; stop and tell the owner if they will not cover it. ElevenLabs is for the voice only.
4. Word times: 16 kHz mono v16.wav, then kit asr/long.py.
5. Build new sets, giant, cast and shots for THIS story. kit/film5 and kit/work5 hold the engine and one finished example (Not My Child): reuse the engine, never its giant, town, shots or music. Vertical needs VERT=1.
6. Check: stills of every shot (nothing blocking faces, camera not inside objects), single-frame jump scan inside shots, captions clear of faces and of the lowest part of the screen, frame count and duration, about -14 LUFS, speech check of the final mix against the script.
   Known traps: light rays must ramp as the sun leaves view; looping clouds must fade before they wrap; poses must ease, never switch.
7. Encode 1080x1920, 30 fps, H.264 + AAC, under 100 MB. Upload as a GitHub release asset and confirm the public link opens.
8. Schedule in Metricool (brand 9208443): TikTok with isAigc true; YouTube as type short, madeForKids false, with its own title. Confirm with getScheduledPosts.
9. Add the story to used_stories/stories.md, commit and push. Delete release assets older than 14 days once their posts are live.
