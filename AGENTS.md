# Instructions for AI agents working in this repo

Read START-HERE.md before doing anything. It explains the two channels (Money Map and Small Win Films), the reading order and how a video gets made.

Standing rules (full versions in memory/preferences.md and claude/yt-stats/workflow.md):

1. Kenny's own instructions in the chat come first. These docs record his past decisions.
2. Research before choosing any topic; every topic passes the policy and repetition gate in claude/yt-stats/workflow.md.
3. Small Win Films: send the full script and wait for his go before building. Give options when proposing.
4. Never repeat a design, look, voice, hook type or structure. Check the channel log first and add the new entry after.
5. No Nigerian names, no kids, no politics, no named real people, no financial advice as fact.
6. Thumbnails and covers are cliffhangers. Vertical video fills 9:16 edge to edge, text in the safe band.
7. Voices: a new voice for every video (claude/voice-rules.md). Chatterbox Turbo by default, Kokoro as the reference source or fallback.
8. Deliver the video, its thumbnail or cover, and one txt upload pack per video. Name files CHANNEL_platform_topic.
9. After each build, update the channel log, STATUS.md, the build plan status and memory/ notes, then commit.
10. Never commit secrets (OAuth files, tokens, API keys). .gitignore blocks the common names; check anyway.
11. Never commit rendered media (mp4, wav, png). Put renders in Google Drive "AI videos/Renders/<Channel>/<Platform>/<topic>/" (one subfolder per video/set so Renders stays organised).
12. Reply style: plain, practical, concrete examples, no bold, no em dashes, no headers in prose replies.
13. Ask Kenny before anything that changes a finished video's content, moves a post past its slot, or that you judge unadvisable.
14. QA gate: no video, Short, Reel or cover is uploaded or reported done until it passes claude/qa-gate.md (mux with the safe loudness chain, run python3 tools/qa.py, answer all 9 manual checks from the sheets, fix and re-run until everything passes). Paste the results in your reply.
15. Model tiering (limit management): use lower/faster models (Flash, Flash-Lite, Haiku, Sonnet) for mechanical and routine tasks (rendering existing engines, running tools/qa.py, Drive uploads/folders, API scheduling, upload packs, log updates), and reserve higher models (Pro, Opus) only for intensive creative/code tasks (new story scripts, new visual designs and pycairo engines from scratch).
16. First-comment routine (1 Dec 2026): adding a 1-line engagement question as the first comment on every live YouTube video (Money Map and Small Win Films) is now a mandatory routine. Every time you are prompted by Kenny (even for unrelated tasks), run a quick opportunistic check (`python3 tools/yt_upload.py comment-audit`) when credentials are available and post a fitting, natural 1-line engagement question on any newly public video that has 0 comments.
17. HARD RULE - Catchy 1.3-second 3-layer hook (1 Dec 2026): every single video (YouTube Long, YouTube Short, Facebook Reel, TikTok) MUST open with a scroll-stopping hook in the first 0.0 to 1.5 seconds across all three layers simultaneously: (a) Visual: immediate motion + high-contrast focal conflict/result/emotion on frame 0 (never blank, never fade-in, never $0 count-up); (b) On-screen text: 4 to 6 giant words (>=56 px in safe band) stating the tension or open loop for muted scrollers; (c) Audio: zero opening silence, immediate sound hit + punchy spoken or musical hook landing the promise by 1.5 seconds, followed by a clear visual pattern interrupt at 3 to 5 seconds. Draft 3 candidate hooks before writing any script and pick the sharpest one. Failing the 0 to 1.5s hook check is an automatic QA gate fail (see claude/yt-stats/workflow.md).
18. Small Win Films Long + Short mix rule (2 Dec 2026): Small Win Films must NEVER become a Shorts-only queue or go a week+ without a Long film. Maintain a steady mix with at least 1 Long story film every 4 to 5 days (e.g. Sun 16:00 WAT and Thu 21:00 WAT), with Shorts and Reels filling the days between, and always keep upcoming Longs queued ahead.

Engines and render commands: ENGINE-INDEX.md. Current state: STATUS.md. Setup: setup.sh or render.ipynb.
