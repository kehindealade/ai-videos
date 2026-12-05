#!/usr/bin/env python3
"""TikTok FYP analytics: audit own posts, scan trend/search signals, score and suggest ideas.

  python3 tools/tiktok_fyp.py audit            diagnose own posts from the Buffer CSV (run tiktok_stats.py report first)
  python3 tools/tiktok_fyp.py trends           live free signals (Google Trends US, autocomplete patterns)
  python3 tools/tiktok_fyp.py score "hook" ... score hooks 0-100 for FYP readiness
  python3 tools/tiktok_fyp.py suggest          trends + built-in format bank, ranked

Scores are heuristics, not TikTok data. TikTok exposes no public trend API, so
trends use Google signals as a proxy for what people are curious about now.
"""
import argparse
import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "claude", "yt-stats", "out", "tiktok", "smallwin_tiktok_posts.csv")
UA = {"User-Agent": "Mozilla/5.0"}
BLOCK = re.compile(r"\b(trump|biden|harris|election|vote|senate|congress|war|shooting|killed|dies|dead|"
                   r"kids?|child|children|toddler|nfl|nba|vs\.?)\b", re.I)

PATTERNS = ["pov ", "things that feel illegal ", "nobody talks about ", "toxic trait ", "unpopular opinion ",
            "why does everyone ", "how to actually ", "tiktok made me buy ", "things i stopped buying ",
            "small wins "]

# Format bank: relatable adult micro-situations that suit silent animated Small Win Films
BANK = [
    ("POV: you rehearsed the call for an hour and they hang up first", "awkward recovery"),
    ("The group chat reply you typed 9 times and never sent", "send-to-a-friend"),
    ("Things that feel illegal but are just adulthood: leaving the party at 9pm", "relatable list"),
    ("You said 'you too' to the waiter. He said enjoy your meal.", "tiny embarrassment"),
    ("Your phone at 1% and the one thing you cannot miss", "tension countdown"),
    ("Payday is in 4 days. The fridge has one egg.", "money relatable"),
    ("The subscription you forgot about for 14 months", "money reveal"),
    ("Toxic trait: saving the receipt 'just in case' for a year", "confession"),
    ("Nobody talks about the 3 seconds after you walk into the wrong room", "shared moment"),
    ("The alarm you set to be productive vs the person who woke up", "self-roast"),
]


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=12).read()


def suggest(q):
    try:
        return json.loads(fetch("https://suggestqueries.google.com/complete/search?client=firefox&q="
                                + urllib.parse.quote(q)))[1]
    except Exception:
        return []


def cmd_audit(_a):
    if not os.path.exists(CSV):
        sys.exit("No CSV. Run: python3 tools/tiktok_stats.py report")
    rows = list(csv.DictReader(open(CSV, newline="")))
    print(f"=== TikTok FYP audit ({len(rows)} posts) ===")
    tot = {"v": 0, "s": 0, "c": 0}
    for r in rows:
        m = json.loads(r["metrics_json"])
        v, aw = m.get("views", 0), m.get("averageTimeWatched", 0)
        flags = []
        if v < 100:
            flags.append("stuck in first test pool (<100 views)")
        if aw and aw < 6:
            flags.append(f"avg watch {aw}s: hook/pace loses viewers (aim >=8s or 60%+ completion on 20s)")
        if not m.get("shares"):
            flags.append("0 shares: no send-to-a-friend trigger")
        if not m.get("comments"):
            flags.append("0 comments: no debate/confession trigger")
        tot["v"] += v; tot["s"] += m.get("shares", 0); tot["c"] += m.get("comments", 0)
        print(f"- {r['caption'][:60]}\n    views {v} | likes {m.get('reactions',0)} | eng {m.get('engagementRate',0)}% | watch {aw}s")
        for f in flags:
            print("    FLAG:", f)
    print(f"Totals: views {tot['v']} shares {tot['s']} comments {tot['c']}")
    print("Verdict: shares and avg watch are the levers. Shorter cut (<=20s), payoff-first hook, one clearly sendable moment.")


def cmd_trends(_a):
    print("=== Google Trends US (proxy for current curiosity) ===")
    try:
        root = ET.fromstring(fetch("https://trends.google.com/trending/rss?geo=US"))
        for it in root.findall(".//item")[:20]:
            t = it.findtext("title", "").strip()
            print(("  skip  " if BLOCK.search(t) else "  ok    ") + t)
    except Exception as e:
        print("  trends unavailable:", e)
    print("\n=== Search autocomplete by viral TikTok pattern ===")
    for p in PATTERNS:
        s = [x for x in suggest(p) if not BLOCK.search(x)][:5]
        print(f"  {p!r}: " + (" | ".join(s) if s else "(none)"))


def score(hook):
    h = hook.lower()
    pts, why = 0, []
    def add(n, ok, label):
        nonlocal pts
        if ok:
            pts += n; why.append(f"+{n} {label}")
    words = len(hook.split())
    add(20, words <= 12, "short hook, readable in 1.5s")
    add(20, bool(re.search(r"\b(pov|never|nobody|stopped|forgot|illegal|toxic|you)\b", h)), "relatable/open-loop word")
    add(15, bool(re.search(r"\b(you|your|we|everyone)\b", h)), "viewer is the subject (share trigger)")
    add(15, bool(re.search(r"\d", h)), "specific number")
    add(15, bool(re.search(r"\b(typed|deleted|waved|hung up|sent|replied|saved|forgot|waiter|alarm|receipt|payday|phone)\b", h)), "concrete visual action")
    add(15, not BLOCK.search(h) and "#" not in h, "policy safe, no spam tags")
    return min(pts, 100), why


def cmd_score(a):
    for hk in a.hooks:
        s, w = score(hk)
        print(f"{s:3d}  {hk}\n     " + ", ".join(w))


def cmd_suggest(a):
    cmd_trends(a)
    print("\n=== Ranked FYP-ready concepts for Small Win Films ===")
    ranked = sorted(((score(t)[0], t, f) for t, f in BANK), reverse=True)
    for s, t, f in ranked:
        print(f"{s:3d}  [{f}] {t}")
    print("\nBuild rules: 18-22s, payoff visible by 2s, one cut every 1.5-2s, end on a loop-back frame, caption = one question.")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="c", required=True)
    for n, f in (("audit", cmd_audit), ("trends", cmd_trends), ("suggest", cmd_suggest)):
        sub.add_parser(n).set_defaults(fn=f)
    sc = sub.add_parser("score"); sc.add_argument("hooks", nargs="+"); sc.set_defaults(fn=cmd_score)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
