---
name: playwright-screen-recorder
description: "Record a web page scroll-through as video with Playwright, then convert it to MP4 or GIF. No vision model needed."
version: 2.0.0
category: media
license: MIT
tags: [playwright, recording, browser, qa, demo]
requires:
  - "Node.js 18+"
  - "Playwright"
  - "ffmpeg"
tested: schema-only
tested_note: Frontmatter and file references validated. The recorder is not run by this repo's CI.
---

# Playwright Screen Recorder

Record a page in headless Chromium and get a video file. The bundled script only scrolls. It does not click, so it is safe to point at a live page.

## When to use

- The user wants a demo clip or README GIF of a web page.
- A QA pass needs a repeatable recording of the same page.

## Steps

1. Install Playwright in the project that will run the script.

   ```bash
   npm install -D playwright
   npx playwright install chromium
   ```

2. Copy `scripts/record.mjs` into that project. Start the dev server if the page is local.

3. Record. `flow` is 1280x800 and quick. `cinema` is 1440x900 and slow.

   ```bash
   node record.mjs http://localhost:3000 ./recordings flow
   ```

   The script prints the path of the WebM file.

4. Convert it.

   ```bash
   # MP4
   ffmpeg -i in.webm -c:v libx264 -crf 20 -pix_fmt yuv420p -vf "scale=1280:-2" -movflags +faststart demo.mp4

   # GIF
   ffmpeg -i in.webm -vf "fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse" -loop 0 demo.gif
   ```

## Verification

- `ffprobe demo.mp4` reports the expected size and a duration above zero.
- Watch the clip once. Check for private data on screen before sharing it.

## Pitfalls

- The server must be running first. The script exits with an error on a failed load.
- The video file is incomplete until the browser context closes.
- To record clicks, add steps before `page.video()`. Point it at test data, not a live account.
- GIFs get large. Keep them short or use MP4.
