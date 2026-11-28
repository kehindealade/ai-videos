import argparse
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=12).read()


def yt_suggest(q, yt_only=True):
    ds = "&ds=yt" if yt_only else ""
    url = f"https://suggestqueries.google.com/complete/search?client=firefox{ds}&q={urllib.parse.quote(q)}"
    return json.loads(fetch(url))[1]


def cmd_us(_args):
    xml = fetch("https://trends.google.com/trending/rss?geo=US")
    root = ET.fromstring(xml)
    print("=== Google Trends US (Live) ===")
    for item in root.findall(".//item")[:15]:
        title = item.findtext("title", "").strip()
        traffic = ""
        for ch in item:
            if ch.tag.endswith("approx_traffic"):
                traffic = ch.text or ""
        print(f"  {title} ({traffic})" if traffic else f"  {title}")


def cmd_moneymap(_args):
    print("=== Money Map: YouTube Search Autocomplete (Winning Patterns) ===")
    seeds = [
        "why is ",
        "why are ",
        "how do banks ",
        "how credit card ",
        "how does ",
    ]
    for s in seeds:
        hits = [x for x in yt_suggest(s, yt_only=True) if "expensive" in x or "money" in x or "work" in x or "cost" in x][:6]
        if not hits:
            hits = yt_suggest(s, yt_only=True)[:5]
        print(f"  [{s.strip()}]: " + " | ".join(hits))

    print("\n=== Money Map: US Consumer & Price News (Google News RSS) ===")
    xml = fetch("https://news.google.com/rss/search?q=consumer+prices+OR+hidden+fees+OR+subscription+price&hl=en-US&gl=US&ceid=US:en")
    root = ET.fromstring(xml)
    for item in root.findall(".//item")[:8]:
        print("  -", item.findtext("title", "").strip())


def cmd_smallwin(_args):
    print("=== Small Win Films: Relatable & Story Autocomplete (YouTube + Web) ===")
    seeds = [
        ("pov you ", False),
        ("when you ", True),
        ("short film about ", True),
        ("animated short film ", True),
        ("everybody ", False),
    ]
    for s, yt_only in seeds:
        hits = yt_suggest(s, yt_only=yt_only)[:6]
        tag = "YT" if yt_only else "Web/TikTok"
        print(f"  [{tag} | {s.strip()}]: " + " | ".join(hits))


def main():
    p = argparse.ArgumentParser(description="Free trends & topic research tool (Google Trends, News RSS, YT/Web autocomplete)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("us", help="Live US Google Trends")
    sub.add_parser("moneymap", help="Money Map topic ideas (YT autocomplete + US consumer news)")
    sub.add_parser("smallwin", help="Small Win Films & TikTok hook ideas (YT + Web autocomplete)")
    args = p.parse_args()
    if args.cmd == "us":
        cmd_us(args)
    elif args.cmd == "moneymap":
        cmd_moneymap(args)
    elif args.cmd == "smallwin":
        cmd_smallwin(args)


if __name__ == "__main__":
    main()
