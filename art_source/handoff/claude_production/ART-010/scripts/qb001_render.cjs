// ART-010 QB001: render each passive SVG source to a 256 x 256 RGBA PNG with the installed Chromium.
// Usage: node qb001_render.js <source dir> <out dir> name [name ...]
// The SVG is placed as an <img> data URL (no script runs inside it) on a transparent page at device scale 1.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [src, out, ...names] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 256, height: 256 }, deviceScaleFactor: 1 });
  for (const n of names) {
    const svg = fs.readFileSync(path.join(src, n + '.svg'));
    const url = 'data:image/svg+xml;base64,' + svg.toString('base64');
    await page.setContent('<html><body style="margin:0;background:transparent">' +
      '<img id="i" width="256" height="256" style="display:block" src="' + url + '"></body></html>');
    await page.waitForFunction(() => document.getElementById('i').complete);
    await page.screenshot({ path: path.join(out, n + '.png'), omitBackground: true,
      clip: { x: 0, y: 0, width: 256, height: 256 } });
  }
  await browser.close();
})();
