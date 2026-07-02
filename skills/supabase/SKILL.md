---
name: supabase
description: Read and write the Jarvis shared database (Supabase) - content queue, posts log, contacts, outreach log, research notes. Use whenever you need to store, look up, or update structured data across sessions.
version: 1.0.0
author: Harib
license: MIT
metadata:
  hermes:
    tags: [Database, Memory, Storage, CRM]
required_environment_variables:
  - name: SUPABASE_URL
    prompt: "Supabase project URL"
    help: "Project Settings > API > Project URL, e.g. https://abcd.supabase.co"
    required_for: "database access"
  - name: SUPABASE_SERVICE_KEY
    prompt: "Supabase service_role key"
    help: "Project Settings > API > service_role (secret) key"
    required_for: "database access"
---

# Supabase (shared brain)

Persistent structured memory for the whole agent system. Use this whenever data should
outlive a single chat: content ideas/drafts, what was posted, contacts, outreach touches,
research findings.

## When to Use
- Save or update a content idea/draft -> `content_queue`
- Record something that was published -> `posts_log`
- Add/look up a person or lead -> `contacts`
- Log an outreach message + next follow-up -> `outreach_log`
- Save a research finding/summary -> `research_notes`

## Tables
- content_queue(topic, platform, draft, status, scheduled_for)
- posts_log(platform, content, ayrshare_id, post_url, status)
- contacts(name, handle, email, org, stage, notes)
- outreach_log(contact_id, channel, message, direction, next_followup)
- research_notes(topic, summary, source_url, tags)

## Quick Reference
Insert:

    python /home/jarvis/.hermes/skills/supabase/scripts/db.py insert content_queue --data '{"topic":"X","platform":"linkedin","status":"idea","draft":"..."}'

Select (PostgREST filters):

    python /home/jarvis/.hermes/skills/supabase/scripts/db.py select content_queue --filter "status=eq.idea" --limit 20

Update:

    python /home/jarvis/.hermes/skills/supabase/scripts/db.py update content_queue --filter "id=eq.5" --data '{"status":"posted"}'

> **⚠️ Shell escaping warning:** The `--data` argument must be valid JSON. Multi-line content breaks shell argument parsing. For content with newlines, use a Python wrapper that calls `json.dumps()` and passes the result as a single argv element. See `references/db-usage.md` for patterns.

## Procedure
1. Pick the right table for the data.
2. Build a small JSON object with only the columns you have.
3. Run db.py with insert/select/update. Report the returned rows to the user.

## Pitfalls
- Filters use PostgREST syntax: eq, gt, lt, like, in. e.g. `status=eq.idea`, `id=eq.5`.
- update and delete REQUIRE a --filter (never mass-update without one).
- Keep JSON valid; quote it with single quotes in the shell.

## Verification
A successful insert/update returns the affected row(s) as JSON. Read the id back to confirm.
