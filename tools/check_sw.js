// Checks that sw.js only ever opens pages on this site when a push
// notification is clicked (2026-12-05 audit). Run: node tools/check_sw.js
// Exits non-zero on any failure.
const fs = require("fs");
const path = require("path");
const src = fs.readFileSync(path.join(__dirname, "..", "sw.js"), "utf8");
const self = { addEventListener() {} };
const clients = {};
eval(src);

const FALLBACK = "https://balticsignalmonitor.com/#status";
const cases = [
  [undefined, FALLBACK], ["", FALLBACK], [null, FALLBACK], [5, FALLBACK],
  ["javascript:alert(1)", FALLBACK], ["data:text/html,x", FALLBACK],
  ["https://evil.example/", FALLBACK],
  ["https://balticsignalmonitor.com.evil.example/", FALLBACK],
  ["http://balticsignalmonitor.com/", FALLBACK],
  ["https://balticsignalmonitor.com/#now", "https://balticsignalmonitor.com/#now"],
  ["/lv/#now", "https://balticsignalmonitor.com/lv/#now"],
];
let failed = 0;
for (const [input, want] of cases) {
  const got = siteUrl(input);
  if (got !== want) { failed++; console.log(`FAIL ${JSON.stringify(input)} -> ${got}, want ${want}`); }
}
console.log(failed ? `${failed} failed` : `sw.js: ${cases.length} checks passed`);
process.exit(failed ? 1 : 0);
