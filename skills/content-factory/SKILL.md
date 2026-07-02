---
name: content-factory
description: Turn one topic into platform-ready social content (LinkedIn, X/Twitter, TikTok script, Instagram caption) in the founder's voice. Use whenever asked to create, draft, or generate social/marketing content.
version: 1.0.0
author: Harib
license: MIT
metadata:
  hermes:
    tags: [Content, Marketing, Social Media, Writing]
    related_skills: [social-distribution]
    config:
      - key: contentfactory.brand_voice
        description: One-line description of the brand voice to write in
        default: "bold, direct, practical, no fluff, no em dashes"
        prompt: "Brand voice (one line)"
      - key: contentfactory.author
        description: Who the content is written as / signed by
        default: "the founder"
        prompt: "Author / persona the content is written as"
---

# Content Factory

Turn a single topic into ready-to-post content for multiple platforms, in a consistent brand voice.

## When to Use
Load this skill whenever the user asks to "make content", "write a post", "create a
LinkedIn/TikTok/X/Instagram post", "draft this week's content", or similar. If the user
also wants it published, hand the finished text to the `social-distribution` skill.

## Inputs
- A **topic** or angle (required).
- Optional: which **platforms** (default: LinkedIn, X, TikTok script, Instagram caption).
- Optional: a **CTA** (call to action) and any link.

## Procedure
1. If brand voice/author config is provided in the skill config block, use it. Otherwise
   default to: bold, direct, practical, no fluff, no em dashes.
2. For each requested platform, produce content tuned to that platform:
   - **LinkedIn**: a scroll-stopping first line, 3-6 short paragraphs, 1 clear takeaway,
     a soft CTA, 3-5 relevant hashtags.
   - **X/Twitter**: a single punchy post under 280 characters, OR a 3-5 tweet thread if
     the topic needs it (label each tweet).
   - **TikTok / Reels / Shorts script**: a 3-second hook line, then 4-7 spoken beats with
     rough timestamps, then an on-screen CTA. Keep it speakable in 30-45 seconds.
   - **Instagram caption**: a hook line, 2-3 short lines, a CTA, 5-10 hashtags.
3. Keep every platform on the same core message so the campaign is cohesive.
4. Return the result as clearly labelled sections, one per platform, so a human can copy
   any single piece. Put the LinkedIn/X text first (these are the easiest to auto-post).

## Output format
Return markdown with one `## <Platform>` heading per platform, the post body beneath, and
hashtags on their own line. End with a one-line summary: `Topic: <topic> | Platforms: <list>`.

## Hand-off to publishing
If the user asked to publish or schedule, do NOT post from this skill. Pass the finished
LinkedIn and/or X text to the `social-distribution` skill, which wraps the Ayrshare API.
Ask the user to confirm before anything goes live unless they already said "post it".

## Pitfalls
- Don't write the same text for every platform — tailor length and format.
- No em dashes; keep the configured brand voice.
- Never invent statistics or quotes. If a number is needed, mark it `[verify]`.

## Verification
Confirm every requested platform has a labelled section, LinkedIn/X are within length
limits, and the core message is consistent across all of them.
