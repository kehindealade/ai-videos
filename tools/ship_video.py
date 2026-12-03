#!/usr/bin/env python3
"""Deterministic two-gate video QA + ship harness (Drive + YouTube + Google Calendar).

Usage:
  python3 tools/ship_video.py --template
  python3 tools/ship_video.py --check job.json
  python3 tools/ship_video.py --ship job.json --qa-verified [--dry-run] [--skip-qa-rerun]

Why two gates:
  1. --check runs tools/qa.py and prints only PASS/FAIL lines + sheet directory so the agent
     must visually inspect every sheet by eye (Rule 14) before shipping.
  2. --ship requires --qa-verified, then deterministically handles Drive folder lookup/creation,
     file uploads, YouTube API scheduling (if YouTube), and Google Calendar sync (Africa/Lagos)
     in one compact JSON response with zero wasted model turns.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

RENDERS_ROOT_ID = "1PC856wvxCVJf0LaUlxImBiZjgcNHthOF"

SAMPLE_JOB = {
    "channel": "Small Win Films",
    "yt_label": "smallwin",
    "platform": "YouTube",
    "format": "YouTube Long",
    "topic_slug": "example-topic",
    "video_path": "/tmp/out/SmallWinFilms_youtube_example-topic.mp4",
    "thumb_path": "/tmp/out/SmallWinFilms_youtube_example-topic_thumb.png",
    "pack_path": "claude/example-engine/SmallWinFilms_youtube_example-topic_pack.txt",
    "srt_path": "",
    "title": "Example Title | Animated Short Film",
    "description": "Full YouTube description here.",
    "tags": "small win films,animated short film",
    "category": "1",
    "lang": "en-US",
    "publish_at_wat": "2026-12-24T21:00:00+01:00",
    "calendar_summary": "SmallWinFilms | YouTube Long | Post: Example Title",
    "related_video_id": "",
    "seo_keyword": "",
    "skip_youtube": False,
}


def run_cmd(cmd, dry_run=False):
    if dry_run:
        return 0, "[DRY-RUN] " + " ".join(cmd), ""
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def ensure_drive_folder(parent_id, name, dry_run=False):
    if dry_run:
        return f"DRYRUN_FOLDER_{name}"
    rc, out, err = run_cmd(["gdrive", "readonly", "ls", parent_id, "--json"])
    if rc == 0 and out.strip():
        try:
            items = json.loads(out)
            for item in items:
                if (
                    item.get("name") == name
                    and item.get("mimeType") == "application/vnd.google-apps.folder"
                ):
                    return item["id"]
        except json.JSONDecodeError:
            pass
    rc, out, err = run_cmd(["gdrive", "mutate", "mkdir", name, "--parent", parent_id])
    if rc != 0:
        raise RuntimeError(f"gdrive mkdir {name} failed: {err or out}")
    m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", out)
    if not m:
        raise RuntimeError(f"Could not parse Drive folder ID from: {out}")
    return m.group(1)


def upload_drive_file(path, parent_id, dry_run=False):
    if not path or not os.path.exists(path):
        return None
    if dry_run:
        return f"DRYRUN_FILE_{os.path.basename(path)}"
    rc, out, err = run_cmd(["gdrive", "mutate", "upload", path, "--parent", parent_id])
    if rc != 0:
        raise RuntimeError(f"gdrive upload {path} failed: {err or out}")
    m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", out)
    return m.group(1) if m else out.strip()


def run_qa(job):
    cmd = [sys.executable, "tools/qa.py", job["video_path"]]
    if job.get("thumb_path"):
        cmd.append(job["thumb_path"])
    rc, out, err = run_cmd(cmd)
    lines = [l for l in (out + "\n" + err).splitlines() if l.strip()]
    summary = [
        l for l in lines
        if l.startswith(("PASS", "WARN", "FAIL", "INFO", "sheets in"))
    ]
    failed = [l for l in summary if l.startswith("FAIL")]
    return rc == 0 and not failed, summary, failed


def run_seo(job):
    kw = job.get("seo_keyword", "").strip()
    if not kw:
        return None
    plat_raw = job.get("platform", "YouTube").lower()
    plat = "tiktok" if "tiktok" in plat_raw else ("facebook" if "facebook" in plat_raw else "youtube")
    cmd = [
        sys.executable, "tools/seo_studio.py", "grade",
        "--platform", plat,
        "--keyword", kw,
        "--title", job.get("title", ""),
        "--desc", job.get("description", ""),
        "--tags", job.get("tags", ""),
        "--json",
    ]
    if job.get("srt_path") and os.path.exists(job["srt_path"]):
        cmd += ["--srt", job["srt_path"]]
    if "long" in job.get("format", "").lower():
        cmd.append("--long")
    rc, out, _ = run_cmd(cmd)
    try:
        return json.loads(out)
    except Exception:
        return None


def add_minutes_iso(iso_str, minutes=30):
    t = dt.datetime.fromisoformat(iso_str)
    return (t + dt.timedelta(minutes=minutes)).isoformat()


def main():
    ap = argparse.ArgumentParser(description="Two-gate QA + deterministic video shipping harness.")
    ap.add_argument("--template", action="store_true", help="Print a sample job JSON template.")
    ap.add_argument("--check", metavar="JOB_JSON", help="Gate 1: run tools/qa.py (and seo_studio if seo_keyword set) and print compact summary.")
    ap.add_argument("--ship", metavar="JOB_JSON", help="Gate 2: upload to Drive, schedule on YouTube, sync Google Calendar.")
    ap.add_argument("--qa-verified", action="store_true", help="Confirm manual visual QA sheets were inspected and passed.")
    ap.add_argument("--skip-qa-rerun", action="store_true", help="Skip re-running tools/qa.py inside --ship.")
    ap.add_argument("--dry-run", action="store_true", help="Print planned actions without calling Drive, YouTube, or Calendar.")
    args = ap.parse_args()

    if args.template:
        print(json.dumps(SAMPLE_JOB, indent=2))
        return 0

    if args.check:
        with open(args.check) as f:
            job = json.load(f)
        ok, summary, failed = run_qa(job)
        payload = {"qa_passed": ok, "summary": summary, "failed": failed}
        seo_res = run_seo(job)
        if seo_res is not None:
            payload["seo"] = seo_res
        print(json.dumps(payload, indent=2))
        return 0 if ok else 1

    if args.ship:
        if not args.qa_verified:
            print("ERROR: Refusing to ship without --qa-verified (open and inspect QA sheets per Rule 14 first).", file=sys.stderr)
            return 2
        with open(args.ship) as f:
            job = json.load(f)

        result = {"dry_run": args.dry_run, "topic_slug": job["topic_slug"]}

        if not args.skip_qa_rerun and not args.dry_run:
            ok, summary, failed = run_qa(job)
            result["qa_summary"] = summary
            if not ok:
                result["error"] = "QA failed"
                print(json.dumps(result, indent=2))
                return 1

        # 1. Drive upload into AI videos/Renders/<channel>/<platform>/<topic_slug>/
        ch_id = ensure_drive_folder(RENDERS_ROOT_ID, job["channel"], dry_run=args.dry_run)
        plat_id = ensure_drive_folder(ch_id, job["platform"], dry_run=args.dry_run)
        topic_id = ensure_drive_folder(plat_id, job["topic_slug"], dry_run=args.dry_run)
        result["drive_folder_id"] = topic_id
        result["drive_url"] = f"https://drive.google.com/drive/folders/{topic_id}"

        uploads = {}
        for key in ("video_path", "thumb_path", "pack_path", "srt_path"):
            p = job.get(key)
            if p:
                uploads[key] = upload_drive_file(p, topic_id, dry_run=args.dry_run)
        result["drive_uploads"] = uploads

        # 2. YouTube upload & schedule (unless skip_youtube is True)
        video_id = ""
        studio_url = ""
        if not job.get("skip_youtube", False):
            yt_cmd = [
                sys.executable, "tools/yt_upload.py", "upload", job["yt_label"],
                "--video", job["video_path"],
                "--title", job["title"],
                "--desc", job["description"],
                "--tags", job.get("tags", ""),
                "--category", str(job.get("category", "1")),
                "--lang", job.get("lang", "en-US"),
                "--publish-at", job["publish_at_wat"],
            ]
            if job.get("thumb_path"):
                yt_cmd += ["--thumb", job["thumb_path"]]
            if job.get("srt_path"):
                yt_cmd += ["--srt", job["srt_path"]]

            rc, out, err = run_cmd(yt_cmd, dry_run=args.dry_run)
            if rc != 0:
                result["error"] = f"yt_upload failed: {err or out}"
                print(json.dumps(result, indent=2))
                return 1
            if args.dry_run:
                video_id = "DRYRUN_VIDEO_ID"
                studio_url = "https://studio.youtube.com/video/DRYRUN_VIDEO_ID/edit"
            else:
                m_vid = re.search(r"video_id=([A-Za-z0-9_-]+)", out)
                m_url = re.search(r"studio_url=(\S+)", out)
                video_id = m_vid.group(1) if m_vid else ""
                studio_url = m_url.group(1) if m_url else (f"https://studio.youtube.com/video/{video_id}/edit" if video_id else "")
            result["video_id"] = video_id
            result["studio_url"] = studio_url

        # 3. Google Calendar sync (Africa/Lagos, silent)
        start_iso = job["publish_at_wat"]
        end_iso = add_minutes_iso(start_iso, 30)
        desc_lines = []
        if studio_url:
            desc_lines.append(f"Studio: {studio_url}")
        if job.get("related_video_id"):
            desc_lines.append(f"Related Video -> {job['related_video_id']}")
        desc_lines.append(f"Drive: {result['drive_url']}")
        desc_lines.append("Reminder: Post first-comment engagement question once live.")
        cal_cmd = [
            "gcalendar", "mutate", "create",
            "--summary", job["calendar_summary"],
            "--start", start_iso,
            "--end", end_iso,
            "--description", "\n".join(desc_lines),
            "--timezone", "Africa/Lagos",
            "--send-updates", "none",
        ]
        rc, out, err = run_cmd(cal_cmd, dry_run=args.dry_run)
        if rc != 0:
            result["calendar_error"] = err or out
        elif args.dry_run:
            result["calendar_event_id"] = "DRYRUN_CAL_ID"
        else:
            m_cid = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", out)
            m_clink = re.search(r"Link:\s*(\S+)", out)
            result["calendar_event_id"] = m_cid.group(1) if m_cid else ""
            result["calendar_url"] = m_clink.group(1) if m_clink else ""

        print(json.dumps(result, indent=2))
        return 0

    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
