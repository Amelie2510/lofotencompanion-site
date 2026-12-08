// Mobile check for index.html at 360 px width (Playwright, installed globally).
// Usage: node tests/check_mobile.js [screenshot.png]
// Exit code 0 when every check passes, 1 otherwise.
'use strict';
const os = require('os');
const path = require('path');
const { chromium } = require('playwright');

const WIDTH = 360;
const file = path.resolve(process.argv[3] || path.join(__dirname, '..', 'index.html'));
const shot = process.argv[2] || path.join(os.tmpdir(), 'lofoten-index-360.png');

(async () => {
  const failures = [];
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: WIDTH, height: 800 } });
    page.on('request', (req) => {
      const url = req.url();
      if (!url.startsWith('file://') && !url.startsWith('data:')) {
        failures.push(`3: network request outside file:// and data: ${url}`);
      }
    });
    await page.goto('file://' + file, { waitUntil: 'load' });

    const r = await page.evaluate((width) => {
      const overflowing = [...document.querySelectorAll('body *')]
        .filter((e) => {
          const b = e.getBoundingClientRect();
          return b.width > 0 && b.right > width;
        })
        .map((e) => `<${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}> right=${Math.round(e.getBoundingClientRect().right)}`);
      const shots = document.querySelector('#screenshots');
      return {
        scrollWidth: document.documentElement.scrollWidth,
        overflowing,
        featureCount: document.querySelectorAll('#features li').length,
        screenshotsExists: !!shots,
        screenshotsVisible: !!shots && shots.getClientRects().length > 0,
      };
    }, WIDTH);

    if (r.scrollWidth > WIDTH) failures.push(`1: scrollWidth ${r.scrollWidth} > ${WIDTH}`);
    for (const o of r.overflowing) failures.push(`2: element sticks out on the right: ${o}`);
    if (r.featureCount !== 8) failures.push(`4: #features li is ${r.featureCount}, expected 8`);
    if (!r.screenshotsExists) failures.push('4: #screenshots missing');
    else if (r.screenshotsVisible) failures.push('4: #screenshots is visible but should be hidden');

    await page.screenshot({ path: shot, fullPage: true });
    console.log(`screenshot: ${shot}`);
  } catch (err) {
    failures.push(`error: ${err.message}`);
  } finally {
    await browser.close();
  }

  if (failures.length) {
    console.log(`FAIL ${file}`);
    for (const f of failures) console.log(`  - ${f}`);
    process.exit(1);
  }
  console.log(`OK ${file}: no horizontal scrolling at ${WIDTH} px, no network requests, 8 features, screenshots hidden`);
})();
