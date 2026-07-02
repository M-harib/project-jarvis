#!/usr/bin/env python3
"""
db.py - read/write the Jarvis Supabase brain via the PostgREST API (stdlib only).

Reads SUPABASE_URL and SUPABASE_SERVICE_KEY from the environment.

Examples:
  # insert a row
  db.py insert content_queue --data '{"topic":"AI advising","platform":"linkedin","status":"idea"}'
  # select rows (optional PostgREST filter + columns + limit)
  db.py select content_queue --filter "status=eq.idea" --select "id,topic,platform" --limit 20
  # update rows matching a filter
  db.py update content_queue --filter "id=eq.5" --data '{"status":"posted"}'

Prints the JSON response. Exit 0 on success, 1 on error.
"""
import argparse, json, os, sys, urllib.request, urllib.error

def req(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers={
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    })
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.read().decode()
    except urllib.error.HTTPError as e:
        print(e.read().decode("utf-8", "replace") or f"HTTP {e.code}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network error: {e.reason}", file=sys.stderr); sys.exit(1)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["insert", "select", "update", "delete"])
    p.add_argument("table")
    p.add_argument("--data", help="JSON object for insert/update")
    p.add_argument("--filter", help="PostgREST filter, e.g. status=eq.idea")
    p.add_argument("--select", default="*", help="columns for select")
    p.add_argument("--limit", type=int)
    a = p.parse_args()

    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    if not base or not key:
        print("ERROR: SUPABASE_URL or SUPABASE_SERVICE_KEY not set", file=sys.stderr); sys.exit(1)

    url = f"{base}/rest/v1/{a.table}"
    if a.action == "select":
        q = [f"select={a.select}"]
        if a.filter: q.append(a.filter)
        if a.limit: q.append(f"limit={a.limit}")
        print(req("GET", url + "?" + "&".join(q), key)); return
    if a.action == "insert":
        print(req("POST", url, key, json.loads(a.data))); return
    if a.action in ("update", "delete"):
        if not a.filter:
            print("ERROR: --filter required for update/delete", file=sys.stderr); sys.exit(1)
        url += "?" + a.filter
        if a.action == "update":
            print(req("PATCH", url, key, json.loads(a.data)))
        else:
            print(req("DELETE", url, key))

if __name__ == "__main__":
    main()
