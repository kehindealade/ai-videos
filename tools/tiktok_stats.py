import argparse
import csv
import json
import os
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOK_FILE = os.path.join(ROOT, "claude", "yt-stats", "buffer_token.json")
OUT_DIR = os.path.join(ROOT, "claude", "yt-stats", "out", "tiktok")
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


def cmd_report(args):
    cfg = load_cfg()
    os.makedirs(OUT_DIR, exist_ok=True)
    targets = [args.label] if args.label else [k for k, v in cfg["channels"].items() if v.get("service") == "tiktok"]
    if not targets:
        raise SystemExit("No TikTok channels found in buffer_token.json")

    q = """
    query($org: OrganizationId!, $ch: ChannelId!) {
      posts(input: { organizationId: $org, filter: { channelIds: [$ch], status: [sent] } }) {
        edges {
          node {
            id
            sentAt
            externalLink
            text
            metricsUpdatedAt
            metrics { type name value unit }
          }
        }
      }
    }
    """
    for lbl in targets:
        ch = cfg["channels"][lbl]
        d = gql(q, {"org": cfg["organization_id"], "ch": ch["id"]})
        edges = d.get("posts", {}).get("edges", [])
        print(f"\n=== TikTok {lbl}: {ch['name']} ({len(edges)} sent posts) ===")
        rows = [["post_id", "sent_at", "external_link", "metrics_updated_at", "metrics_json", "caption"]]
        for ed in edges[: args.limit]:
            n = ed["node"]
            m_dict = {m["type"]: m["value"] for m in (n.get("metrics") or [])}
            summary = " ".join(f"{k}={v}" for k, v in m_dict.items()) or "metrics_pending"
            cap = (n.get("text") or "").replace("\n", " ")[:65]
            print(f"  {(n.get('sentAt') or '')[:10]} | {summary} | {cap}")
            rows.append([
                n["id"],
                n.get("sentAt") or "",
                n.get("externalLink") or "",
                n.get("metricsUpdatedAt") or "",
                json.dumps(m_dict),
                (n.get("text") or "").replace("\n", " "),
            ])
        csv_path = os.path.join(OUT_DIR, f"{lbl}_posts.csv")
        with open(csv_path, "w", newline="") as f:
            csv.writer(f).writerows(rows)
        print(f"  saved: {csv_path}")


def main():
    p = argparse.ArgumentParser(description="TikTok analytics reporter via Buffer GraphQL API")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("report", help="Fetch sent TikTok post metrics and save CSV")
    pr.add_argument("label", nargs="?", help="Optional channel label (default: all TikTok channels)")
    pr.add_argument("--limit", type=int, default=25)
    args = p.parse_args()
    if args.cmd == "report":
        cmd_report(args)


if __name__ == "__main__":
    main()
