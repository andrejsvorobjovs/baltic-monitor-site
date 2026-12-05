// Browser check of the readout's fail-open behaviour, all 5 languages.
//
//   node tools/check_readout.js            (needs Playwright + Chromium)
//
// Serves the working tree to a headless browser (no network) and asserts
// what a visitor must and must not see. Exit code 1 on any failure.
//
// Why this exists: until 2026-12-05 a page whose status.json failed to
// load showed "Status unavailable" beside a GREEN, pulsing dot, because
// green was the CSS default. Nothing caught it; an outside review did.
// A false all-clear is the one failure this project must never ship, so
// the case now has a check that fails loudly.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const LANGS = ['', 'et/', 'lv/', 'lt/', 'ru/'];
const GREEN = 'rgb(87, 179, 122)';   // --ok
const base = JSON.parse(fs.readFileSync(path.join(ROOT, 'status.json')));
base.last_run_utc = new Date().toISOString();   // fresh, not stale
base.status_text = 'Operating normally';
const LT = {
  as_of: '2026-12-04', window_days: 30, trend_days: 7,
  news: { level: 'ELEVATED', trend: 'up', since: '2026-11-11' },
  sensors: { level: 'LOW', trend: 'flat', since: '2026-10-09', seasonal_adjusted: false },
};

let failures = 0;
function check(ok, what) {
  if (!ok) { failures++; console.log('FAIL ' + what); }
}

async function page(browser, lang, status) {
  const p = await browser.newPage({ viewport: { width: 390, height: 900 } });
  const errors = [];
  p.on('pageerror', (e) => errors.push(e.message));
  await p.route('**/*', (r) => {
    const u = new URL(r.request().url());
    if (u.pathname === '/status.json') {
      if (status === 'fail') return r.abort();
      if (status === 'hang') return;             // never answers: "loading"
      return r.fulfill({ contentType: 'application/json', body: JSON.stringify(status) });
    }
    let f = path.join(ROOT, decodeURIComponent(u.pathname));
    if (u.pathname.endsWith('/')) f = path.join(f, 'index.html');
    if (u.hostname !== 'site.test' || !fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
    return r.fulfill({ path: f });
  });
  await p.goto('https://site.test/' + lang, { waitUntil: 'domcontentloaded' });
  await p.waitForTimeout(700);
  return { p, errors };
}

const dot = (p) => p.evaluate(() => getComputedStyle(document.getElementById('status-dot')).backgroundColor);

(async () => {
  const browser = await chromium.launch();
  for (const lang of LANGS) {
    const L = lang || 'en/';

    let { p, errors } = await page(browser, lang, 'fail');
    check((await dot(p)) !== GREEN, L + ' failed status: dot must not be green');
    const meaning = await p.evaluate(() => document.getElementById('rt-meaning').textContent);
    const errText = await p.evaluate(() => document.getElementById('status-error').textContent);
    check(meaning && meaning === errText, L + ' failed status: card must carry the not-an-all-clear sentence');
    check(errors.length === 0, L + ' failed status: JS errors ' + errors);
    await p.close();

    ({ p, errors } = await page(browser, lang, 'hang'));
    check((await dot(p)) !== GREEN, L + ' loading: dot must not be green before status arrives');
    await p.close();

    ({ p, errors } = await page(browser, lang, Object.assign({}, base, { longterm: LT })));
    check((await dot(p)) === GREEN, L + ' normal status: dot should be green');
    const lt = await p.evaluate(() => {
      const d = document.getElementById('rt-lt-row');
      return { shown: !d.hidden, open: d.open, items: d.querySelectorAll('li').length };
    });
    check(lt.shown && !lt.open && lt.items === 2, L + ' 30-day trend: shown, folded, two parts ' + JSON.stringify(lt));
    const logo = await p.evaluate(() => { const i = document.querySelector('.wm-logo'); return i && i.complete && i.naturalWidth > 0; });
    check(logo, L + ' header logo loads');
    check(errors.length === 0, L + ' normal status: JS errors ' + errors);
    await p.close();

    ({ p, errors } = await page(browser, lang, Object.assign({}, base, { longterm: { error: 'could_not_compute' } })));
    const sum = await p.evaluate(() => document.getElementById('rt-lt-sum').textContent);
    check(/:\s*\S/.test(sum), L + ' 30-day trend error is visible in the summary, not hidden: "' + sum + '"');
    await p.close();

    ({ p, errors } = await page(browser, lang, Object.assign({}, base, { status_text: undefined })));
    check((await dot(p)) !== GREEN, L + ' missing status_text: dot must not be green');
    await p.close();
  }
  await browser.close();
  console.log(failures ? failures + ' check(s) failed' : 'all readout checks passed');
  process.exit(failures ? 1 : 0);
})();
