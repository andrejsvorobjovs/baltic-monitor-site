// Every page moves itself from http to https, and only on the real domain.
//   node tools/check_https.js
const fs = require("fs"), path = require("path"), vm = require("vm");
const { execSync } = require("child_process");
const ROOT = path.join(__dirname, "..");
const code = fs.readFileSync(path.join(ROOT, "lockdown.js"), "utf8");
let bad = 0;
function check(name, ok) { if (!ok) { bad++; console.log("FAIL " + name); } }

function landsOn(url) {
  const u = new URL(url);
  let to = null;
  const location = { protocol: u.protocol, hostname: u.hostname, host: u.host,
    pathname: u.pathname, search: u.search, hash: u.hash, replace: (x) => { to = x; } };
  const el = { style: {}, appendChild() {}, setAttribute() {} };
  vm.runInNewContext(code, { location, window: {}, setInterval() {}, setTimeout() {}, console,
    fetch: () => new Promise(() => {}), AbortController,
    document: { readyState: "complete", documentElement: { lang: "en" }, body: el,
      getElementById: () => null, createElement: () => el, addEventListener() {} } });
  return to;
}
check("http moves, path and alert id kept",
  landsOn("http://balticsignalmonitor.com/lv/?a=1#alert-BSM-1") ===
  "https://balticsignalmonitor.com/lv/?a=1#alert-BSM-1");
check("https stays", landsOn("https://balticsignalmonitor.com/lv/") === null);
check("local preview stays", landsOn("http://localhost:8000/") === null);
const pages = execSync("git ls-files '*.html'", { cwd: ROOT }).toString().trim().split("\n")
  .filter((p) => !p.startsWith("google"));
for (const p of pages) {
  check(p + " loads lockdown.js", /<script[^>]+src="\/lockdown\.js/.test(fs.readFileSync(path.join(ROOT, p), "utf8")));
}
console.log(bad ? bad + " FAILED" : "https checks passed (" + pages.length + " pages)");
process.exit(bad ? 1 : 0);
