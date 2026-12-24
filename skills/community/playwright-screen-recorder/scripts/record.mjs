// Record a slow scroll through a page as WebM. No clicks, so it cannot change data.
// Usage: node record.mjs <url> <output-dir> [flow|cinema]
import { chromium } from "playwright";

const [url, outDir, mode = "flow"] = process.argv.slice(2);
const MODES = {
  flow: { width: 1280, height: 800, pause: 400 },
  cinema: { width: 1440, height: 900, pause: 1200 },
};
if (!url || !outDir || !MODES[mode]) {
  console.error("usage: node record.mjs <url> <output-dir> [flow|cinema]");
  process.exit(2);
}

const { width, height, pause } = MODES[mode];
const browser = await chromium.launch();
try {
  const context = await browser.newContext({
    viewport: { width, height },
    recordVideo: { dir: outDir, size: { width, height } },
  });
  const page = await context.newPage();
  const response = await page.goto(url, { waitUntil: "load" });
  if (response && !response.ok()) throw new Error(`${url} returned ${response.status()}`);

  const pageHeight = await page.evaluate(() => document.documentElement.scrollHeight);
  const steps = Math.min(20, Math.ceil(pageHeight / (height / 2)));
  for (let i = 0; i < steps; i++) {
    await page.mouse.wheel(0, height / 2);
    await page.waitForTimeout(pause);
  }

  const video = page.video();
  await context.close(); // the file is complete only after the context closes
  console.log(await video.path());
} finally {
  await browser.close();
}
