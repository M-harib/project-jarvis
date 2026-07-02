#!/usr/bin/env python3
"""
post.py - publish or schedule a social post via the Ayrshare API (stdlib only).

Usage:
  post.py --platforms linkedin,twitter --text "Hello world"
  post.py --platforms linkedin --text "..." --schedule 2026-07-01T13:00:00Z
  post.py --platforms instagram --text "..." --media https://example.com/img.jpg

Reads AYRSHARE_API_KEY from the environment.
Prints the Ayrshare JSON response to stdout. Exit code 0 on success, 1 on error.
"""
import argparse
import json
import os
import sys
import urllib.request
import urllib.error

API_URL = "https://api.ayrshare.com/api/post"


def main():
    p = argparse.ArgumentParser(description="Post to social media via Ayrshare")
    p.add_argument("--platforms", required=True,
                   help="comma-separated, e.g. linkedin,twitter")
    p.add_argument("--text", required=True, help="the post text")
    p.add_argument("--media", default=None,
                   help="optional image/video URL")
    p.add_argument("--schedule", default=None,
                   help="optional future UTC ISO time, e.g. 2026-07-01T13:00:00Z")
    args = p.parse_args()

    key = os.environ.get("AYRSHARE_API_KEY")
    if not key:
        print("ERROR: AYRSHARE_API_KEY is not set", file=sys.stderr)
        sys.exit(1)

    body = {
        "post": args.text,
        "platforms": [x.strip().lower() for x in args.platforms.split(",") if x.strip()],
    }
    if args.media:
        body["mediaUrls"] = [args.media]
    if args.schedule:
        body["scheduleDate"] = args.schedule

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        API_URL, data=data, method="POST",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            out = resp.read().decode("utf-8")
            print(out)
            sys.exit(0)
    except urllib.error.HTTPError as e:
        # Ayrshare returns useful JSON error bodies even on 4xx
        err = e.read().decode("utf-8", "replace")
        print(err or f"HTTP {e.code}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
