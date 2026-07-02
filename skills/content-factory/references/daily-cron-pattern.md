# Daily Content Factory Cron Pattern

This documents the working pattern for the daily LinkedIn draft generation cron job.

## Workflow

1. **Find a specific, timely topic** (past week) at intersection of AI + automation + education
   - Search for concrete launches, research findings, policy changes, case studies
   - Avoid generic overviews ("AI in education")
   - Target: "Khan Academy's new AI tutor", "university automating admissions with LLMs", "state policy on AI grading"

2. **Extract key facts** from 1-2 credible sources
   - University press releases, research papers, reputable tech news
   - Note specific names, dates, measurable outcomes

3. **Generate LinkedIn post** using content-factory brand voice
   - Bold, direct, practical, no fluff, no em dashes
   - Hook → 3-5 short paragraphs → clear takeaway → soft CTA → 3-5 hashtags

4. **Save to content_queue** via Supabase db.py
   - Use Python wrapper to handle JSON escaping for multi-line drafts
   - Status: "drafted"

5. **Deliver draft** to home channel with "reply 'post it' to publish" note

## Search Query Patterns That Worked

```
"June 2026" AI education launch tool university
"S. Joe Qin" "AI for education" "Lingnan University" marking feedback
AI tools reshape higher education automating marking June 2026
"May 2026" Khan Academy Khanmigo A/B testing improvement
Khan Academy "Building a Better AI Tutor" 2026 learnings
"next-item correctness" Khanmigo 2026
```

## Sources That Yielded Concrete Topics

- University press releases (ln.edu.hk, university newsrooms)
- phys.org / sciencedirect for research papers
- Microsoft Source blog for product launches
- Asia Research News for Asian university innovations
- **Khan Academy Blog (blog.khanacademy.org)** - detailed product test results with metrics
- **AIMs Collaboratory** - summaries of Khan Academy research posts

## JSON Escaping Solution

See `supabase/references/db-usage.md` - the key insight: never pass raw multi-line JSON via shell. Use Python subprocess with `json.dumps()`.

## Verification Checklist

- [ ] Topic is specific and timely (not generic)
- [ ] Hook stops scroll in first line
- [ ] 3-5 short paragraphs (not walls of text)
- [ ] One clear takeaway stated explicitly
- [ ] Soft CTA invites engagement
- [ ] 3-5 relevant hashtags
- [ ] No em dashes (use -- or semicolons)
- [ ] Saved to content_queue with status="drafted"
- [ ] Draft delivered with "post it" instruction