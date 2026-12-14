// node src/render.js --from 0 --to 9 --fps 30 --scale 1 --out cache/frames [--jpg]
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
const a = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf('--' + k); return i >= 0 ? a[i + 1] : d; };
const from = +opt('from', 0), to = +opt('to', 9), fps = +opt('fps', 30), scale = +opt('scale', 1);
const out = opt('out', 'cache/frames'), jpg = a.includes('--jpg');
fs.mkdirSync(out, { recursive: true });
const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(fs.existsSync);

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME });
  const page = await browser.newPage();
  await page.goto('file:///' + path.resolve(__dirname, 'scene.html').replace(/\\/g, '/'));
  await page.evaluate(() => document.fonts.ready);
  const n = Math.round((to - from) * fps);
  const fmt = jpg ? 'image/jpeg' : 'image/png';
  for (let i = 0; i < n; i++) {
    const t = from + i / fps;
    const data = await page.evaluate(([t, s, f]) => { drawFrame(t, s); return document.getElementById('c').toDataURL(f, 0.92); }, [t, scale, fmt]);
    fs.writeFileSync(path.join(out, String(i).padStart(5, '0') + (jpg ? '.jpg' : '.png')), Buffer.from(data.split(',')[1], 'base64'));
  }
  await browser.close();
  console.log(`${n} frames -> ${out}`);
})().catch(e => { console.error(e); process.exit(1); });
