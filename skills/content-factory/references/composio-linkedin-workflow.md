# Composio LinkedIn Posting Workflow

This workspace uses Composio (not Ayrshare) for LinkedIn publishing. The user has an active LinkedIn connection via Composio.

## Prerequisites
- Active Composio LinkedIn connection (verified via `COMPOSIO_SEARCH_TOOLS` → `toolkit_connection_statuses`)
- Session ID from `COMPOSIO_SEARCH_TOOLS` must be passed to all subsequent calls

## Step-by-step

### 1. Get author URN
```python
COMPOSIO_MULTI_EXECUTE_TOOL(
    session_id="<session_id>",
    tools=[{"tool_slug": "LINKEDIN_GET_MY_INFO", "arguments": {}}]
)
```
Returns `id` like `cj9Fn_YhAv` → author URN is `urn:li:person:<id>`

### 2. Create post
```python
COMPOSIO_MULTI_EXECUTE_TOOL(
    session_id="<session_id>",
    tools=[{
        "tool_slug": "LINKEDIN_CREATE_LINKED_IN_POST",
        "arguments": {
            "author": "urn:li:person:<id>",
            "commentary": "<post text>",
            "visibility": "PUBLIC"
        }
    }]
)
```
Returns `x_restli_id` like `urn:li:share:7476766814702624769`

### 3. Known quirk
- `LINKEDIN_GET_POST_CONTENT` with that URN returns **403 Forbidden** immediately after creation
- This is a LinkedIn API limitation, not a failure
- Verify by checking the LinkedIn profile directly or waiting a few minutes

### 4. Update Supabase
```bash
python /home/jarvis/.hermes/skills/supabase/scripts/db.py update content_queue \
  --filter "id=eq.<id>" --data '{"status":"posted"}'
```

## Session management
- `COMPOSIO_SEARCH_TOOLS` with `{generate_id: true}` creates a new session
- Pass the returned `session_id` to ALL subsequent `COMPOSIO_MULTI_EXECUTE_TOOL` calls
- The session persists for the workflow

---

## Daily Draft Generation (Cron) — Read-Only Path

When running as a scheduled cron (no user present to approve), the flow is:
1. Search web for specific, timely AI+automation+education topic
2. Generate LinkedIn draft via content-factory
3. Save to `content_queue` via Supabase db.py (using Python json.dumps wrapper)
4. Deliver draft text to home channel with "reply 'post it' to publish" note
5. **DO NOT auto-post** — human approval required

The composio posting flow (steps 1-4 above) is only used when human replies "post it".