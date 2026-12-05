import argparse
import datetime
import json
import os
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOK_FILE = os.path.join(ROOT, "claude", "yt-stats", "buffer_token.json")
API_URL = "https://api.buffer.com"


def load_cfg():
    if not os.path.exists(TOK_FILE):
        raise SystemExit(f"Missing {TOK_FILE}. Run python3 tools/restore_creds.py first.")
    return json.load(open(TOK_FILE))


def gql(query, variables=None):
    cfg = load_cfg()
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg['api_key']}",
            "User-Agent": "ai-videos/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')}")
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {json.dumps(data['errors'], indent=2)}")
    return data["data"]


def cmd_channels(_args):
    cfg = load_cfg()
    q = "query($org: OrganizationId!) { channels(input: { organizationId: $org }) { id name service } }"
    d = gql(q, {"org": cfg["organization_id"]})
    for ch in d.get("channels", []):
        print(f"{ch['service']:10s} | {ch['id']} | {ch['name']}")


def cmd_queue(args):
    cfg = load_cfg()
    ch = cfg["channels"][args.label]
    q = """
    query($org: OrganizationId!, $ch: ChannelId!) {
      posts(input: { organizationId: $org, filter: { channelIds: [$ch], status: [scheduled] } }) {
        edges { node { id dueAt status text } }
      }
    }
    """
    d = gql(q, {"org": cfg["organization_id"], "ch": ch["id"]})
    edges = d.get("posts", {}).get("edges", [])
    print(f"=== Buffer queue: {args.label} ({ch['name']}) [{len(edges)} scheduled] ===")
    for ed in edges:
        n = ed["node"]
        print(f"  {n.get('dueAt')} | {n['id']} | {(n.get('text') or '')[:65].replace(chr(10), ' ')}")


def to_utc_iso(s):
    dt = datetime.datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=1)))
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_schedule(args):
    cfg = load_cfg()
    ch = cfg["channels"][args.label]
    text = open(args.caption_file).read().strip() if args.caption_file else (args.caption or "")
    first_comment = open(args.comment_file).read().strip() if args.comment_file else (args.first_comment or None)

    video_obj = {"url": args.video_url}
    if args.thumb_url:
        video_obj["thumbnailUrl"] = args.thumb_url

    if ch["service"] == "tiktok":
        meta = {"tiktok": {"title": (args.title or text)[:90], "isAiGenerated": bool(args.ai)}}
    else:
        fb_meta = {"type": "reel"}
        if first_comment:
            fb_meta["firstComment"] = first_comment
        meta = {"facebook": fb_meta}

    inp = {
        "channelId": ch["id"],
        "text": text,
        "assets": [{"video": video_obj}],
        "schedulingType": "automatic",
        "mode": "customScheduled" if args.publish_at else "addToQueue",
        "needsApproval": False,
        "metadata": meta,
    }
    if args.publish_at:
        inp["dueAt"] = to_utc_iso(args.publish_at)

    m = """
    mutation($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess {
          post { id status dueAt }
        }
        ... on InvalidInputError { message }
        ... on UnexpectedError { message }
      }
    }
    """
    d = gql(m, {"input": inp})
    print(json.dumps(d["createPost"], indent=2))


def main():
    p = argparse.ArgumentParser(description="Buffer GraphQL API Reels & TikTok scheduler")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("channels", help="List connected Buffer channels")

    pq = sub.add_parser("queue", help="List scheduled posts for a channel label")
    pq.add_argument("label", choices=["moneymap", "smallwin", "smallwin_tiktok"])

    ps = sub.add_parser("schedule", help="Schedule a Facebook Reel or TikTok via Buffer")
    ps.add_argument("label", choices=["moneymap", "smallwin", "smallwin_tiktok"])
    ps.add_argument("--video-url", required=True, help="Public HTTPS URL of the .mp4 file")
    ps.add_argument("--thumb-url", help="Optional public HTTPS URL of cover image")
    ps.add_argument("--title", help="Optional TikTok title")
    ps.add_argument("--caption")
    ps.add_argument("--caption-file")
    ps.add_argument("--first-comment")
    ps.add_argument("--comment-file")
    ps.add_argument("--publish-at", help="ISO time e.g. 2026-12-01T23:00:00+01:00 (omit to addToQueue)")
    ps.add_argument("--ai", action="store_true", help="Mark TikTok post as AI-generated (realistic AI voice)")

    args = p.parse_args()
    if args.cmd == "channels":
        cmd_channels(args)
    elif args.cmd == "queue":
        cmd_queue(args)
    elif args.cmd == "schedule":
        cmd_schedule(args)


if __name__ == "__main__":
    main()
