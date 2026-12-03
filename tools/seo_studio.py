#!/usr/bin/env python3
"""Free cross-platform SEO studio (vidIQ-style research, title ideas & pack grader)
for YouTube, TikTok, and Facebook Reels.

Zero paid APIs required: uses live YouTube & Google autocomplete + Google News RSS,
and optionally enriches with YouTube Data API competitor/tag data when OAuth is active.

Usage:
  python3 tools/seo_studio.py research "why is hotel checkout so expensive"
  python3 tools/seo_studio.py titles "checking bank account"
  python3 tools/seo_studio.py grade --platform youtube --keyword "car insurance" \
      --title "Why Is Car Insurance So Expensive? (The $2,357 Bill Breakdown)" \
      --desc path/to/desc.txt --tags "car insurance,why is car insurance expensive"
  python3 tools/seo_studio.py grade --platform facebook --keyword "bank account" \
      --desc "Why do I squint at my bank app like it lowers the balance? #adulting #relatable #smallwinfilms"
  python3 tools/seo_studio.py grade --platform tiktok --keyword "checking bank app" \
      --desc "POV checking your bank app with one eye closed #relatableanimation #adulting #payday #smallwinfilms"
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter

UA = {"User-Agent": "Mozilla/5.0"}

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "in", "on",
    "at", "for", "with", "by", "from", "and", "or", "it", "its", "this", "that",
    "your", "you", "my", "me", "i", "we", "they", "do", "does", "did", "so", "not",
}

META_BAIT_PATTERNS = [
    r"\bcomment\s+below\b",
    r"\bdrop\s+a\s+comment\b",
    r"\btag\s+a\s+friend\b",
    r"\btag\s+someone\b",
    r"\bshare\s+this\s+with\b",
    r"\blike\s+if\s+you\b",
    r"\bdouble\s+tap\b",
    r"\bfollow\s+us\s+for\s+more\b",
]

TIKTOK_SPAM_TAGS = {"#fyp", "#foryou", "#foryoupage", "#viral", "#viralvideo", "#trending", "#xyzbca"}

POWER_WORDS = {
    "why", "how", "secret", "hidden", "actually", "real", "truth", "never",
    "every", "worst", "first", "last", "stop", "trap", "scam", "cost", "costs",
    "bill", "paid", "broke", "rich", "nobody", "pov", "when", "left", "zero",
}


def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def suggest(query, yt_only=True):
    ds = "&ds=yt" if yt_only else ""
    url = f"https://suggestqueries.google.com/complete/search?client=firefox{ds}&q={urllib.parse.quote(query)}"
    try:
        data = json.loads(fetch(url))
        return [str(x).strip() for x in data[1] if str(x).strip()]
    except Exception:
        return []


def news_headlines(query, limit=6):
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en-US&gl=US&ceid=US:en"
    try:
        root = ET.fromstring(fetch(url))
        return [item.findtext("title", "").strip() for item in root.findall(".//item")[:limit]]
    except Exception:
        return []


def core_tokens(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS and len(w) > 1]


def slug_tag(phrase):
    cleaned = re.sub(r"[^a-z0-9]+", "", phrase.lower())
    return f"#{cleaned}" if cleaned else ""


def build_hashtags(keyword, phrases, count=4):
    tags = []
    seen = set()
    candidates = [keyword] + phrases[:12]
    for p in candidates:
        words = [w for w in re.findall(r"[a-z0-9]+", p.lower()) if w not in STOP_WORDS]
        if 1 <= len(words) <= 3:
            t = "#" + "".join(words)
            if 4 <= len(t) <= 24 and t not in seen and t not in TIKTOK_SPAM_TAGS:
                seen.add(t)
                tags.append(t)
        if len(tags) >= count:
            break
    return tags


def build_yt_tags(keyword, phrases, max_chars=440):
    tags = []
    seen = set()
    total = 0
    for item in [keyword] + phrases:
        t = item.strip().lower()
        if not t or t in seen or len(t) > 55:
            continue
        add_len = len(t) + (1 if tags else 0)
        if total + add_len > max_chars:
            break
        seen.add(t)
        tags.append(t)
        total += add_len
    return tags


def is_relevant(phrase, q_tokens):
    if not q_tokens:
        return True
    p_tokens = set(core_tokens(phrase))
    # Match exact token or shared 4-char prefix (e.g. hotel/hotels, fee/fees)
    for qt in q_tokens:
        if qt in p_tokens:
            return True
        if len(qt) >= 4 and any(pt.startswith(qt[:4]) for pt in p_tokens):
            return True
    return False


def cmd_research(args):
    q = args.query.strip()
    q_tokens = core_tokens(q)
    yt_base = [h for h in suggest(q, yt_only=True) if is_relevant(h, q_tokens)]
    web_base = [h for h in suggest(q, yt_only=False) if is_relevant(h, q_tokens)]

    # Expand with targeted modifiers (fast, free, zero quota)
    yt_ext = list(yt_base)
    for mod in ["why", "how", "explained", "2026", "pov", "a", "e", "i", "s", "w"]:
        for hit in suggest(f"{q} {mod}", yt_only=True)[:4]:
            if hit not in yt_ext and is_relevant(hit, q_tokens):
                yt_ext.append(hit)

    # Demand signal based on autocomplete depth
    n_base = len(yt_base)
    n_ext = len(yt_ext)
    if n_base >= 8 and n_ext >= 20:
        demand = "HIGH"
    elif n_base >= 4 or n_ext >= 10:
        demand = "MEDIUM"
    else:
        demand = "LOW (consider broadening phrasing)"

    all_phrases = list(dict.fromkeys(yt_ext + web_base))
    yt_tags = build_yt_tags(q, yt_ext)
    tt_tags = build_hashtags(q, all_phrases, count=4)
    fb_tags = build_hashtags(q, yt_base or all_phrases, count=3)
    headlines = news_headlines(q, limit=5)

    out = {
        "query": q,
        "demand_signal": demand,
        "yt_autocomplete_count": n_base,
        "yt_expanded_count": n_ext,
        "top_yt_searches": yt_base[:10],
        "top_web_tiktok_phrases": web_base[:8],
        "recommended_yt_tags": ", ".join(yt_tags),
        "recommended_tiktok_hashtags": " ".join(tt_tags),
        "recommended_fb_hashtags": " ".join(fb_tags),
        "us_news_hooks": headlines,
    }

    if args.json:
        print(json.dumps(out, indent=2))
        return 0

    print(f"=== SEO Studio Research: {q} ===")
    print(f"Demand signal: {demand} (YT direct={n_base}, expanded={n_ext})")
    print("\nTop YouTube searches people actually type:")
    for s in yt_base[:10]:
        print(f"  - {s}")
    if web_base:
        print("\nTop Web / TikTok phrasing:")
        for s in web_base[:8]:
            print(f"  - {s}")
    print(f"\nSuggested YouTube tags ({len(out['recommended_yt_tags'])} chars):")
    print(f"  {out['recommended_yt_tags']}")
    print(f"\nSuggested TikTok hashtags (niche, no spam):")
    print(f"  {out['recommended_tiktok_hashtags']}")
    print(f"\nSuggested Facebook hashtags:")
    print(f"  {out['recommended_fb_hashtags']}")
    if headlines:
        print("\nUS News angles / fresh numbers:")
        for h in headlines:
            print(f"  - {h}")
    return 0


def cmd_titles(args):
    q = args.query.strip()
    yt_hits = suggest(q, yt_only=True)
    anchor = yt_hits[0] if yt_hits else q
    anchor_tc = anchor.title()

    candidates = [
        ("Search + Dollar/Number Shock", f"{anchor_tc} (The Real Cost Breakdown)"),
        ("Paradox / Open Loop", f"Why {anchor_tc} Makes Zero Sense"),
        ("Personal Friction / POV", f"POV: {anchor_tc} Hits Too Close"),
        ("Myth vs Math", f"What Nobody Tells You About {anchor_tc}"),
        ("Short Punch (Mobile/Short)", f"{anchor_tc}? Here's Why."),
    ]
    print(f"=== Title Ideas for: {q} (anchor: {anchor}) ===")
    for style, t in candidates:
        flag = "OK" if len(t) <= 62 else "TRIM (>62 chars)"
        print(f"  [{style}] ({len(t)} chars, {flag}) {t}")
    if yt_hits:
        print("\nLive YT autocomplete seeds to weave in:")
        for h in yt_hits[:8]:
            print(f"  - {h}")
    return 0


def read_text_or_file(val):
    if not val:
        return ""
    if os.path.exists(val) and os.path.isfile(val):
        with open(val, encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    return val.strip()


def grade_metadata(platform, keyword, title, desc, tags="", srt_text="", is_long=False):
    checks = []
    score = 0
    max_score = 0

    def add(points, passed, label, detail, warn_only=False):
        nonlocal score, max_score
        max_score += points
        if passed:
            score += points
            status = "PASS"
        elif warn_only:
            score += points // 2
            status = "WARN"
        else:
            status = "FAIL"
        checks.append({"status": status, "label": label, "detail": detail})

    kw_tokens = core_tokens(keyword)
    title_l = title.lower()
    desc_l = desc.lower()
    hashtags = re.findall(r"#[A-Za-z0-9_]+", desc)

    if platform == "youtube":
        # 1. Title length
        tlen = len(title)
        add(15, 30 <= tlen <= 65, "Title length", f"{tlen} chars (ideal 35-62; <=65 avoids mobile cutoff)", warn_only=(20 <= tlen <= 75))
        # 2. Keyword in title (front-loaded)
        front = title_l[:48]
        kw_hits_title = sum(1 for k in kw_tokens if k in title_l)
        kw_hits_front = sum(1 for k in kw_tokens if k in front)
        ratio = kw_hits_title / max(1, len(kw_tokens))
        add(20, ratio >= 0.6 and kw_hits_front >= 1, "Keyword in title", f"matched {kw_hits_title}/{len(kw_tokens)} core words ({kw_hits_front} in first 48 chars)")
        # 3. CTR hook signal (number, $, ?, or power word)
        has_hook = bool(re.search(r"[\$\d\?]", title)) or any(w in set(re.findall(r"[a-z]+", title_l)) for w in POWER_WORDS)
        add(15, has_hook, "CTR hook trigger", "title has number, $, question, or tension word" if has_hook else "add a concrete number, $, ?, or tension word")
        # 4. Keyword in first 150 chars of description
        first_150 = desc_l[:150]
        kw_hits_desc = sum(1 for k in kw_tokens if k in first_150)
        add(15, kw_hits_desc >= max(1, len(kw_tokens) // 2), "Description hook (first 150 chars)", f"matched {kw_hits_desc}/{len(kw_tokens)} core words in opening 150 chars")
        # 5. Description depth
        min_desc = 250 if is_long else 100
        add(10, len(desc) >= min_desc, "Description depth", f"{len(desc)} chars (want >= {min_desc})", warn_only=(len(desc) >= min_desc // 2))
        # 6. Hashtags
        add(5, 1 <= len(hashtags) <= 5, "Hashtags", f"{len(hashtags)} hashtags in description (ideal 2-3, max 5)", warn_only=(len(hashtags) == 0))
        # 7. Tags
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        add(10, len(tag_list) >= 5 and len(tags) <= 500, "Tags", f"{len(tag_list)} tags, {len(tags)}/500 chars", warn_only=(len(tag_list) >= 2))
        # 8. Chapters (Long only)
        if is_long:
            ch_count = len(re.findall(r"(?m)^\s*\(?\d{1,2}:\d{2}", desc))
            add(10, ch_count >= 3, "Chapters", f"{ch_count} timestamps found (want >= 3 on Longs)")
        # 9. Spoken-word / SRT alignment
        if srt_text:
            srt_l = srt_text.lower()
            srt_hits = sum(1 for k in kw_tokens if k in srt_l)
            add(15, srt_hits >= max(1, len(kw_tokens) // 2), "Spoken transcript alignment", f"matched {srt_hits}/{len(kw_tokens)} core words in .srt captions")

    elif platform == "tiktok":
        first_line = desc.splitlines()[0] if desc else ""
        # 1. Searchable keyword in caption
        kw_hits = sum(1 for k in kw_tokens if k in desc_l)
        add(30, kw_hits >= max(1, len(kw_tokens) // 2), "Searchable caption phrase", f"matched {kw_hits}/{len(kw_tokens)} core words in caption")
        # 2. Hook length
        add(20, 25 <= len(first_line) <= 130, "Opening caption hook", f"{len(first_line)} chars on line 1 (ideal 30-110)", warn_only=(len(first_line) <= 160))
        # 3. Niche hashtags (3-5)
        add(25, 3 <= len(hashtags) <= 6, "Hashtag count", f"{len(hashtags)} hashtags (ideal 3-5 niche tags)", warn_only=(2 <= len(hashtags) <= 7))
        # 4. No generic dead spam tags (#fyp, #viral)
        bad_tags = [h for h in hashtags if h.lower() in TIKTOK_SPAM_TAGS]
        add(25, not bad_tags, "No dead spam tags", "clean niche tags" if not bad_tags else f"remove generic tags: {', '.join(bad_tags)}")

    elif platform == "facebook":
        first_line = desc.splitlines()[0] if desc else ""
        # 1. Opening hook before "See more"
        add(25, 20 <= len(first_line) <= 125, "Opening hook (<125 chars)", f"{len(first_line)} chars on line 1 (stays above See More)", warn_only=(len(first_line) <= 150))
        # 2. Searchable keyword
        kw_hits = sum(1 for k in kw_tokens if k in desc_l)
        add(25, kw_hits >= max(1, len(kw_tokens) // 2), "Searchable keyword", f"matched {kw_hits}/{len(kw_tokens)} core words")
        # 3. Hashtags (3-5)
        add(20, 2 <= len(hashtags) <= 5, "Hashtag count", f"{len(hashtags)} hashtags (ideal 3-5)", warn_only=(1 <= len(hashtags) <= 7))
        # 4. Zero Meta engagement bait
        bait_hits = [p for p in META_BAIT_PATTERNS if re.search(p, desc_l)]
        add(30, not bait_hits, "Zero Meta engagement bait", "clean (no throttled bait phrases)" if not bait_hits else f"FAIL: Meta throttles bait matching {bait_hits}")

    pct = round(100 * score / max(1, max_score))
    return {"platform": platform, "keyword": keyword, "score": pct, "checks": checks}


def cmd_grade(args):
    desc = read_text_or_file(args.desc)
    srt_text = read_text_or_file(args.srt) if args.srt else ""
    res = grade_metadata(
        platform=args.platform,
        keyword=args.keyword,
        title=args.title or "",
        desc=desc,
        tags=args.tags or "",
        srt_text=srt_text,
        is_long=args.long,
    )
    if args.json:
        print(json.dumps(res, indent=2))
        return 0 if res["score"] >= 70 else 1

    print(f"=== SEO Studio Grade ({res['platform'].upper()}): {res['score']}/100 ===")
    for c in res["checks"]:
        print(f"  {c['status']:4s}  {c['label']}: {c['detail']}")
    return 0 if res["score"] >= 70 else 1


def main():
    p = argparse.ArgumentParser(description="Free cross-platform SEO studio (YouTube, TikTok, Facebook)")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("research", help="Free live keyword, tag, hashtag & news research")
    r.add_argument("query", help="Topic or seed phrase")
    r.add_argument("--json", action="store_true")

    t = sub.add_parser("titles", help="Generate CTR title candidates anchored to live autocomplete")
    t.add_argument("query", help="Topic or seed phrase")

    g = sub.add_parser("grade", help="Grade upload pack SEO (0-100) for YouTube, TikTok, or Facebook")
    g.add_argument("--platform", choices=["youtube", "tiktok", "facebook"], required=True)
    g.add_argument("--keyword", required=True, help="Primary target keyword phrase")
    g.add_argument("--title", default="", help="Video title (required for YouTube)")
    g.add_argument("--desc", required=True, help="Description/caption text or path to text file")
    g.add_argument("--tags", default="", help="Comma-separated YouTube tags")
    g.add_argument("--srt", default="", help="Optional .srt file path to check spoken keyword alignment")
    g.add_argument("--long", action="store_true", help="Flag YouTube Long video (checks chapters & depth)")
    g.add_argument("--json", action="store_true")

    args = p.parse_args()
    if args.cmd == "research":
        return cmd_research(args)
    if args.cmd == "titles":
        return cmd_titles(args)
    if args.cmd == "grade":
        return cmd_grade(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
