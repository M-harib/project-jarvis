# Supabase db.py Usage Reference

## The Problem: Shell Escaping JSON with Newlines

The `db.py` script expects `--data` to be a valid JSON string. When passing via shell, newlines and special characters must be properly escaped.

## Solution: Use a JSON File

Instead of inline JSON, write to a file and pass with `@`:

```bash
python db.py insert content_queue --data @/path/to/draft.json
```

The `@` prefix tells the script to read from file (need to add this feature to db.py) - **currently NOT supported**.

## Current Workaround: Use python -c with file read

```python
import json, subprocess

data = {
    "topic": "...",
    "platform": "linkedin",
    "status": "drafted",
    "draft": "multi\nline\ncontent"
}

with open('/tmp/draft.json', 'w') as f:
    json.dump(data, f)

subprocess.run(['python', 'db.py', 'insert', 'content_queue', '--data', f"@{open('/tmp/draft.json').read()}"], check=True)
```

**Wait - db.py doesn't support @ file syntax.** It uses `json.loads(a.data)` directly.

## Working Approach: Single-line JSON with \n escapes

```bash
python db.py insert content_queue --data '{"topic":"X","platform":"linkedin","status":"drafted","draft":"line1\\nline2"}'
```

Note: Double-escape newlines as `\\n` for shell + JSON.

## Better: Use Python Directly

```python
import subprocess, json

draft = """Multi
line
content"""

data = json.dumps({
    "topic": "X",
    "platform": "linkedin", 
    "status": "drafted",
    "draft": draft
})

# Pass as single argument - Python handles the escaping
subprocess.run(["python", "db.py", "insert", "content_queue", "--data", data], check=True)
```

This works because Python's `json.dumps()` produces properly escaped JSON, and passing it as a single argv element avoids shell interpretation.

## Key Takeaways

1. **Never embed raw newlines in shell command** - they break argument parsing
2. **Use Python's json.dumps()** to generate the --data argument programmatically
3. **Pass as single argv element** - avoid shell string interpolation
4. **For cron/automation**: Write a small Python wrapper script that constructs the JSON and calls db.py

## Recommended Pattern for Content Factory Cron

Create a wrapper script that:
1. Generates the draft content (string with real newlines)
2. Calls `json.dumps()` on the full payload
3. Invokes `db.py insert content_queue --data <json_string>` via subprocess

## Verified Working Pattern (from daily content cron)

```python
import subprocess, json

draft = """Multi-line
content with real
newlines"""

data = json.dumps({
    "topic": "Specific topic",
    "platform": "linkedin",
    "status": "drafted",
    "draft": draft
})

result = subprocess.run([
    "python", "/home/jarvis/.hermes/skills/supabase/scripts/db.py", 
    "insert", "content_queue", "--data", data
], capture_output=True, text=True)
```

Key: `json.dumps()` handles all escaping. Pass as single argv element — avoids shell interpretation entirely.