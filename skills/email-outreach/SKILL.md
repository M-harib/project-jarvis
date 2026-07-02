---
name: email-outreach
description: Draft and send email, triage the inbox, and run outreach to brands/leads/people - in the founder's voice - logging every touch and follow-up to the Supabase brain. Use for anything involving email or outreach.
version: 1.0.0
author: Harib
license: MIT
metadata:
  hermes:
    tags: [Email, Outreach, Gmail, CRM, Sales]
    related_skills: [supabase, content-factory]
---

# Email & Outreach

Handle email and outreach end to end using the connected Gmail account (via Composio),
and keep the CRM in Supabase up to date.

## Prerequisites
- Gmail connected through Composio (the agent has GMAIL_* tools available).
- The `supabase` skill installed (for contacts + outreach_log).

## When to Use
- "Draft/send an email to X"
- "Check / triage my inbox", "what needs a reply?"
- "Reach out to <brand/person> about <thing>"
- "Who do I owe a follow-up?"

## Core Rules
- Voice: bold, direct, practical, warm. No fluff, no em dashes. Short paragraphs.
- ALWAYS draft first and show the user. NEVER send without explicit confirmation
  (e.g. the user says "send it"), unless they clearly said to send directly.
- Personalize every outreach - reference something specific about the recipient.
- After any outreach email goes out, log it (see Logging) so nothing slips.

## Procedures

### Draft / send an email
1. Write the draft in the voice above. Show it to the user.
2. On confirmation, use the Composio Gmail "send email" tool (search Composio tools for
   the Gmail send action if unsure of the exact name).
3. Then log it (see Logging).

### Triage the inbox
1. Use the Composio Gmail "fetch/list emails" tool to pull recent unread.
2. Summarize as a short list: sender - one-line gist - suggested action (reply / ignore / schedule).
3. Flag anything urgent or time-sensitive first. Offer to draft replies.

### Outreach to a new person/brand
1. If the user gives a name/handle/email, first upsert them into `contacts` via the
   supabase skill (name, handle, email, org, stage "contacted", notes).
2. Draft a personalized outreach email. Show it. Send on confirmation.
3. Log the touch to `outreach_log` with a sensible next_followup date (default +5 days).

### Follow-ups due
1. Use the supabase skill to select from outreach_log where next_followup is today or earlier.
2. List who is due, with the last message context, and offer to draft follow-ups.

## Logging (always, via the supabase skill)
After sending outreach:
- Upsert/ensure the person in `contacts`.
- Insert into `outreach_log`: {contact_id, channel:"email", message:"<short summary>",
  direction:"out", next_followup:"<YYYY-MM-DD>"}.

Example:

    python ${HERMES_SKILL_DIR}/../supabase/scripts/db.py insert outreach_log --data '{"channel":"email","message":"Intro to <brand> re collab","direction":"out","next_followup":"2026-07-05"}'

## Pitfalls
- Never send without confirmation.
- Keep subject lines short and specific (no clickbait).
- Don't invent facts about the recipient; if unsure, keep it general but personal.
- Respect unsubscribe / do-not-contact requests immediately.

## Verification
Confirm: the email actually sent (Gmail tool returned success), and a row was written to
outreach_log. Report both back to the user.
