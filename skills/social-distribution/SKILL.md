---
name: social-distribution
description: Publish or schedule social media posts to LinkedIn, X/Twitter, Instagram, Facebook, TikTok and more via the Ayrshare API. Use after content is written and the user wants it posted or scheduled.
version: 1.0.0
author: Harib
license: MIT
metadata:
  hermes:
    tags: [Social Media, Publishing, Distribution, Automation]
    related_skills: [content-factory]
required_environment_variables:
  - name: AYRSHARE_API_KEY
    prompt: "Ayrshare API key"
    help: "Create a free account at https://www.ayrshare.com, link your social accounts, then copy the API key from the dashboard."
    required_for: "posting and scheduling to social platforms"
---

# Social Distribution (Ayrshare)

Publish or schedule a post to one or more connected social accounts through a single API.

## When to Use
Load this skill when the user wants to actually **post**, **publish**, **schedule**, or
**distribute** content. Usually called right after `content-factory` produces the text.

## Prerequisites
- An Ayrshare account with the target social accounts linked in its dashboard.
- `AYRSHARE_API_KEY` set (Hermes will prompt for it on first load).
- Free plan posts to 1 linked profile, ~20 posts/month. LinkedIn and X/Twitter are the
  easiest to connect; Instagram and TikTok require business/creator accounts linked in
  Ayrshare first.

## Quick Reference
Post immediately:

    python ${HERMES_SKILL_DIR}/scripts/post.py --platforms linkedin,twitter --text "Your post text"

Schedule for later (UTC, ISO 8601):

    python ${HERMES_SKILL_DIR}/scripts/post.py --platforms linkedin --text "..." --schedule 2026-07-01T13:00:00Z

Attach an image:

    python ${HERMES_SKILL_DIR}/scripts/post.py --platforms linkedin --text "..." --media https://example.com/img.jpg

## Procedure
1. Confirm the final text and the target platforms with the user (unless they already
   said "post it now").
2. Run the helper script with `--platforms` and `--text`. Add `--schedule` for future
   posts and `--media` for an image/video URL.
3. The script prints the Ayrshare JSON response. Report back the per-platform status and
   any post IDs or post URLs. If a platform errored, surface the exact error message.

## Pitfalls
- Platform names are lowercase: `linkedin`, `twitter`, `instagram`, `facebook`, `tiktok`.
- `--schedule` must be a future UTC time in ISO 8601, e.g. `2026-07-01T13:00:00Z`.
- Instagram/TikTok require a `--media` URL (they reject text-only posts).
- Never post without explicit user confirmation unless they clearly asked to publish.

## Verification
Check the script output: a successful post has `"status": "success"` and a `postIds`
array. Read those back to the user. On failure, report the `action`/`message` fields.
