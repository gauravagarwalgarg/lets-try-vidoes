# Sub-Skill: Full YouTube Upload Package (`/studio package`)

Turn a QA-passed `.mp4` and its `scene-spec.json` into a complete, upload-ready YouTube description, chapters, titles, tags, hashtags, and 3 A/B thumbnail concepts grounded in `.claude/skills/youtube/references/`.

## Reference Files

- `../../youtube/references/seo-playbook.md`
- `../../youtube/references/thumbnail-ctr-guide.md`
- `../../youtube/references/shorts-playbook.md`
- `../../youtube/sub-skills/metadata.md`
- `../../youtube/sub-skills/thumbnail.md`

## Execution Steps

1. Read `renders/<project>/scene-spec.json` and run `ffprobe` (or MCP `generate_youtube_package`) to get the **actual rendered duration** and scene start timestamps.
2. Build **3 Title Variants** (Search-optimised, Browse-optimised, Hybrid `<100` chars, primary keyword in first `40` chars). For Shorts (`9:16`), keep titles `20–40` chars (`4–6` words).
3. Build **Full YouTube Description** (`<5000` chars):
   - Lines 1–2: High-CTR hook + primary keyword in first 25 words (visible before "Show More").
   - Exact `0:00` **Timestamps / Chapters** derived from `scene-spec.json` (minimum 3 chapters for long-form, each >= 10s).
   - 3D Stack / Tools Used summary (transparent disclosure + helpful developer links).
   - Resources, Social links, and 3–5 **Hashtags** at the bottom.
4. Build **Tags** (`<500` chars, comma-separated, primary keyword first) and **3 A/B Thumbnail Briefs** (or generate via NanoBanana MCP if configured) following the Information Split Rule.
5. Save everything to `renders/<project>/YOUTUBE_UPLOAD_PACKAGE.md`.
