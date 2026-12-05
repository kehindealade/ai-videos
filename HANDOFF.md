# Handoff (5 Dec 2026)

No secrets are in this file. Read START-HERE.md and AGENTS.md first, then this.

## Credentials
- Drive file "ai-videos-secrets.json" (ID 1cLOX0v-2oKPOHAeomF7IyBzGJjMYIw72) holds YouTube OAuth (moneymap, smallwin), Facebook tokens and the Buffer token.
- Fresh VM: run `python3 tools/restore_creds.py` to restore. Saved again on 5 Dec after the last changes.
- YouTube OAuth is in Testing mode and expires after 7 days. If you see invalid_grant, re-authorize and run `python3 tools/restore_creds.py save`.
- Buffer: no thumbnailUrl on videos, no firstComment on the free plan.

## Setup
`WITH_CHATTERBOX=1 bash setup.sh` for rendering. Only work in ai-videos, never science-simulations.

## Done recently
- Small Win 22s batch (Ep 6 to 8) scheduled on TikTok to 11 Dec, FB Reels 13 to 17 Dec, YT Shorts G2EJEVwuwC4, CSkTjXKAA98, c2RgdNJUsIo.
- Money Map Real Receipt Ep 2 (hotel fees): FB Reel 15 Dec, YT Long NsKG3HG09tU 16 Dec, YT Short tUVutEgS-48 18 Dec.
- Tools added: tools/seo_studio.py, tools/tiktok_fyp.py (audit, trends, score, suggest), qa.py upgrades (hard gate 10).
- First comments posted on all live videos as of 5 Dec (run `python3 tools/yt_upload.py comment-audit` each session).

## TikTok revamp (in progress)
- TikTok paused for new scheduling; 7 posts already in Buffer run to Fri 11 Dec. Kenny has not yet said whether to cancel them.
- Audit: 950 views over 7 posts, 0 shares, 0 comments, average watch 3.4 to 8s.
- Proposed 12 titles awaiting Kenny's pick (recommended 1, 3, 7, 12):
  1 group chat reply typed 9 times and never sent
  2 phone at 1% and the thing you cannot miss
  3 subscription forgotten for 14 months
  4 saying "you too" to the waiter
  5 toxic trait: keeping the receipt a year
  6 POV: rehearsed the call, they hang up first
  7 3 things to cancel this weekend that cost \$400 a year (Money Map)
  8 hotel fee not on the booking page (Money Map)
  9 check one line on your pay stub (Money Map)
  10 why your bank shows pending for 3 days (Money Map)
  11 grocery receipt trick, bottom 3 lines (Money Map)
  12 things that feel illegal but are not: returning without a receipt (Money Map)
- Next: Kenny picks, run the repetition and policy gate, send full scripts for his go, then build 18 to 22s videos (payoff in 2s, loop-back end, one-question caption).

## Open items
- Thumbnails for 6 older Longs still need illustrated art: 8_DTbdUUeag, cpkgsLCPb0o, 8jR4VSKJW10, _tfBiK2TYwE, XWSeKhpOvuI, c-nXIXzdTTo. The image generator quota was exhausted on 4 Dec.
- `set-thumb` is not in tools/yt_upload.py (an edit failed); thumbnails were set inline in Python.
