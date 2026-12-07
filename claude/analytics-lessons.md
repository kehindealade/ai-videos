# Analytics lessons (apply to every future video, every platform)

Source: first analytics review, 21 Nov 2026 (Kenny's YouTube Studio and Facebook screenshots plus yt-stats data for Small Win Films). Do not re-edit videos already made; apply these to every new long video, film, Short, Facebook Reel and TikTok on both channels. Add new lessons at the bottom with a date after each review.

## Baseline numbers (beat these)

- YouTube long film (Bad Day, 3:09): 46% still watching at 0:11, 25% at 0:40, 21% at 1:10, 18% finish. Average view 47 s (25%). YouTube rated the opening far below similar videos (relative retention 0.07 to 0.09), while the middle was much better (0.5).
- YouTube by device: phone average view 17 s, TV 65 s, desktop 95 s.
- YouTube Shorts: Bad Day Short about 100 views in its first 36 hours, more than both long films together. Money Map Bitcoin Short 23 views in its first day; bank Short 7 in 3 days.
- YouTube long videos: Two Cups 19, Bad Day 39, banks 10, Bitcoin 3 views. Long videos get almost no reach yet.
- Money Map traffic: 52.1% from YouTube search (the one source that works for it). Small Win Films: Shorts feed 44.6%, Suggested 39.5%, search 8.7% (only a false match).
- Facebook Reels: about 230 views each, then they flatten after about 6 hours. 3-second hold: Small Win Films 22% (51 of 229), Money Map 27% (73 of 271). 1-minute views: 2 of 229 and 6 of 271. Follows 0 on both Pages.
- Audience: 100% new viewers, 0 subscribers on Small Win Films; 34.9% of its views from the Philippines (Shorts feed).

## Rules from these numbers

1. Opening (all videos, all platforms): the first frame is the most dramatic or surprising frame of the video, with motion and sound on frame 1 and big on-screen text that asks a question or states the tension (8 words or fewer). No slow setup, no establishing shots, no title cards before the hook. Goal: more than 40% still watching at 3 s on Facebook, more than 60% at 0:10 on YouTube long videos.
2. Story films: the cold open is at most 5 seconds, then the story starts at once. Something new happens on screen every 2 to 3 seconds in the first 30 seconds. The question raised in the first seconds must be clearly in play by 0:30, since viewers who reach 1:00 stay to the end.
3. Phone first: most viewers are on phones and leave after 17 s on average. Text at least 2x the size that reads on desktop, faces large (at least a third of the frame height), one idea per screen, check every key frame at phone size before rendering.
4. Facebook Reels and TikTok: 45 to 60 seconds maximum (1-minute views are near zero). The payoff (twist, answer, ending) lands before 0:45. Still a complete story on its own, full-bleed 9:16 (see claude/vertical-video-rules.md).
5. Shorts are the reach engine: every long video or film gets one YouTube Short (changed from 2 or 3 by Kenny on 24 Nov 2026), a complete mini-story with a loop and the long video set as the Related video. Standalone Shorts not cut from a long video are separate and keep the calendar full, so a Short still goes out most days.
6. Money Map topics: choose evergreen, searchable topics ("how X makes money", "why is X so expensive") for long videos, since search drives the channel. News topics (crashes, price spikes) go out as Shorts and Reels only, unless the keyword-gap scan shows low competition for a long video.
7. Give people a reason to follow: recurring series names, a consistent character or format per series, an end card that names the next episode, a pinned comment question on YouTube, and a follow line on the Facebook end card. Track subscribers and follows per video.
8. Small Win Films search: titles and descriptions must target phrases people type for the story (from `suggest`), since search currently brings almost nothing. Check after 7 days which search terms found each film.
9. After every post, record in the channel log: Facebook 3-second rate and 1-minute views, YouTube retention at 0:10, 0:30 and the end, phone average view, traffic sources and search terms. Compare against the baseline above and note which change helped.

## Review 2: 1 Dec 2026 (live API pull across Money Map YT/FB, Small Win YT/FB/TikTok)

Key numbers (3 Nov to 1 Dec 2026):
- Money Map YouTube: 203 live views across 7 public videos (93% Shorts, 7% Longs), 3 subs (all from 17 Nov; 0 since). Top Short: Printer Ink (105 views, 65.9% AVP, ranking in YT Search for "printer ink" and "why is printer ink expensive"). Bitcoin Short hit 104.9% AVP (36s on 35s). 100% of thresholded country views are US; YT Search averages 52s watch time. Banks Long (11 views) lost 80% by 0:24 (rel 0.03).
- Small Win Films YouTube: 800 live views across 7 public videos (83% Shorts, 17% Longs), 1 sub. Shorts broke out (Two Cups 292, Heartbreak 264, Bad Day 114, Email 44 in <16h), but AVP is 40% to 48% and engaged-view ratio is 15% to 32%, capping Shorts around 250 to 300 views. Related Video drives 53% of total channel watch time (63 of 118 min, 42s avg view). Longs lose 50% to 75% by 0:27 (rel 0.04 to 0.14) then hold flat to the end (31 Texts holds 17% from 0:54 to 2:51). Top countries: PH (68), IT (33); mobile AVD 17s vs desktop 50s / TV 44s. Zero likes on all 3 Longs.
- Facebook Reels: Buffer migration on 29 Nov fixed the Meta direct-API shadow-cap (Small Win jumped 13x to 221 plays vs 13 to 20 via Meta API; Money Map jumped 6x to 90 plays vs 13 to 17 via Meta API). New bottleneck is watch time: Small Win 3 Alarms averaged 1.79s (4.5% of 40s), Money Map Thanksgiving 2.79s (8.0%), whereas Black Friday held 12.46s (41.5% of 30s). Zero new followers from 1,541 total FB Reel plays.
- Small Win Films TikTok (@smallwinfilms via Buffer): first 3 posts hit 46 views / 3 likes (6.52% eng), 52 views / 4 likes (7.69% eng), and 2 likes / 8.42s avg watch on post 1.

Rules added from 1 Dec 2026 review:
10. Facebook Reels posting: 100% via Buffer (`tools/buffer_reels.py`), never direct Meta Graph API `/video_reels`. Length strictly 28 to 40s. Test a 3-second spoken Chatterbox hook on frame 1 with a sharp audio hit and bold 4 to 6 word text in the upper safe band to lift average watch time from 2 to 4s to 8s+.
11. Long-form 0:00 to 0:15 cold open: frame 1 shows the painful final dollar number or sharpest emotional beat with immediate motion and sound; seconds 2 to 8 show the twist; seconds 8 to 15 state the exact payoff so viewers stay past 0:30.
12. Small Win Shorts tightening and US pull: cut Shorts to 26 to 33s with frame-1 conflict so engaged-view ratio clears 40% and AVP clears 65% to 70%; anchor relatable scenarios in unmistakable US everyday moments (US dollar receipts, rent checks, 9-to-5 office badges, US prices).
13. Conversion and series continuity (all channels): every video ends with a 2-second cliffhanger teasing the next episode plus a follow/subscribe cue, and every live upload gets a 1-line pinned comment question to drive comments, likes, and return views.
14. Money Map US-first format: prioritize personal US bill autopsies ("The Real Receipt" format, everyday US costs like car insurance, hidden fees, printer ink) over broad macro explainers, and always pair breakout Shorts with a companion Long linked via Related Video.

## Review 3: 3 Dec 2026 (live FB + TikTok pull; YT OAuth 7-day token expired)

Key numbers (3 Dec 2026):
- Money Map FB: 792 media views, 83 follows. Printer ink 132 plays (4.3s avg), 2027 tax brackets 91 plays (4.3s avg). Highest retention remains Black Friday (12.3s) and Bitcoin (8.5s).
- Small Win FB: 1,032 media views, 1 follow. 3 Alarms 222 plays (1.8s avg), Group chat 9 plays (2.1s avg). Highest retention remains Bad Day (5.9s) and First Paycheck (5.6s).
- Small Win TikTok (6 posts): Rewrite Email 6 Times 82 views / 6 reactions (7.32% eng, 4.3s avg), Group Chat 81 views (2.47% eng, 3.4s avg), Two Cups 57 views (7.02% eng, 4.9s avg), First Paycheck 52 views (7.69% eng, 5.9s avg), 0 shares/comments so far.

Rules added from 3 Dec 2026 review:
15. Tight standalone verticals (18 to 26 s): cut standalone Shorts, Facebook Reels and TikToks from 38-45s down to 18-26s with a visual change every 1.5 to 2.0s and zero static holds so completion/AVP can clear 80% to 100% and break out of the 200-view testing pool.
16. Spoken-hook default on vertical feeds: test a 1.5 to 3.0s Chatterbox Turbo spoken hook + sharp frame-0 SFX hit on Facebook Reels and TikTok (plus Money Map Shorts) to beat the 2 to 4s music-only swipe ceiling; run explicit head-to-head controls against music+SFX only when measuring.
17. Short 4 to 7 day iteration batches: stop building 20 days ahead blindly while channels are under 100 followers. Build 3 to 4 videos (4 to 7 days of runway), pull full YT/FB/TikTok stats, double down on what holds past 10s, and cut what gets swiped at 2s.



## Review 4: 7 Dec 2026 (live YT + FB + TikTok pull)

Key numbers (7 Dec 2026):
- Money Map YT: 4 subs, 261 views (11 videos). Printer Ink 105 views vs macro/policy topics (Social Security 19, China debt 14, Black Friday 15).
- Small Win YT: 1 sub, 953 views (11 videos). Two Cups 290 views, Posted a Photo 265 views, Bad Day 114 views.
- Money Map FB: 83 follows, 811 media views. Bitcoin 197 plays (8.5s avg), Thanksgiving 179 plays, Printer 132 plays. Early Dec slots dipped to 1 to 5 plays.
- Small Win FB: 1 follow, 1,040 media views. Nov stories hit 224 to 244 plays (1.8 to 5.9s avg); early Dec dipped to 2 to 10 plays.
- Small Win TikTok: 1,056 views across 8 posts, 0 shares, 0 comments, 3.6 to 6.8s avg watch.

Hard rules added from 7 Dec 2026 review (also stored as AGENTS.md Rule 22):
18. 3-second swipe defense + loop-back: every vertical (18 to 22s) must have a visual pattern interrupt at 2.5 to 4.0s and a 1.5s loop-back into frame 0.
19. Sendable/debate trigger + manual first comment: every vertical script needs one shareable or split-choice moment plus a specific 1-line question posted immediately after publish on TikTok/FB.
20. Concrete next-episode cliffhanger for subs/follows: replace generic "Follow for more" endings with a specific 2s tease of the next episode, and link every YT Short to its companion Long via Related Video.
21. Money Map everyday consumer traps only on YT Long: prioritize "Why X Costs So Much" and hidden-fee breakdowns over macro/policy topics.
22. Facebook Reels morning US slots: schedule FB Reels on Wed 14:00 WAT (8 a.m. ET), Thu 15:00 WAT (9 a.m. ET), and Sun 16:00 WAT (10 a.m. ET) per Buffer's 14M-post study.
