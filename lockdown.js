// Lockdown banner (2026-12-06).
//
// The owner can declare, from his private Telegram chat, that this project
// may be compromised (/lockdown, baltic-monitor-push lib/lockdown.js).
// Every page then shows this banner, in the page's own language, until he
// lifts it. Public posting stops at the same moment.
//
// Wording: "may be compromised", not "hijacked". The owner may press it on
// suspicion, before anyone knows what happened, and the banner must be
// true in every case. It tells readers the one thing that matters: do not
// act on anything this site says, go to official sources.
//
// Fail open: only a clear {"locked": true} shows the banner. A failed
// fetch, a 503 ({"locked": null}) or anything odd shows nothing, so an
// outage at Vercel can never put a false "compromised" banner on the site.
// Checked on load and every 60 s, so it appears without a reload.
// Text goes in with textContent only.

// First, the secure address (2026-12-24). http://balticsignalmonitor.com
// answered 200 with the whole site and www redirected TO http, because
// "Always Use HTTPS" is off in Cloudflare. Over http anyone on the same
// Wi-Fi can rewrite the level, and browser alerts do not work at all. It
// lives here because this is the one script on every page. It helps the
// reader nobody is attacking yet; it cannot stop someone already rewriting
// the page, who would simply remove this line. The Cloudflare switch does.
if (location.protocol === "http:" && location.hostname === "balticsignalmonitor.com") {
  location.replace("https://" + location.host + location.pathname + location.search + location.hash);
}

(function () {
  "use strict";
  var URL_ = "https://baltic-monitor-push.vercel.app/api/lockdown";
  var TEXT = {
    en: ["THIS MONITOR MAY BE COMPROMISED.",
         "Do not trust any alert, level or message from it until further notice. Follow official government sources."],
    lv: ["ŠIS MONITORS VAR BŪT KOMPROMITĒTS.",
         "Līdz turpmākam paziņojumam neuzticieties nevienam tā brīdinājumam, līmenim vai ziņai. Sekojiet oficiālajiem valsts avotiem."],
    lt: ["ŠIS MONITORIUS GALI BŪTI PAŽEISTAS.",
         "Iki tolesnio pranešimo nepasitikėkite jokiu jo įspėjimu, lygiu ar pranešimu. Sekite oficialius valstybės šaltinius."],
    et: ["SEE MONITOR VÕIB OLLA KOMPROMITEERITUD.",
         "Kuni edasise teateni ärge usaldage ühtegi selle hoiatust, taset ega teadet. Jälgige ametlikke riiklikke allikaid."],
    ru: ["ЭТОТ МОНИТОР МОЖЕТ БЫТЬ СКОМПРОМЕТИРОВАН.",
         "До дальнейшего уведомления не доверяйте ни одному его предупреждению, уровню или сообщению. Следите за официальными государственными источниками."]
  };
  var ID = "lockdown-banner";

  function show() {
    if (document.getElementById(ID)) return;
    var lang = (document.documentElement.lang || "en").slice(0, 2);
    var t = TEXT[lang] || TEXT.en;
    var box = document.createElement("div");
    box.id = ID;
    box.setAttribute("role", "alert");
    box.style.cssText = "position:sticky;top:0;z-index:2147483647;background:#b00020;color:#fff;" +
      "padding:16px;font:600 17px/1.4 system-ui,sans-serif;text-align:center;" +
      "box-shadow:0 2px 8px rgba(0,0,0,.4)";
    var head = document.createElement("div");
    head.style.cssText = "font-size:20px;font-weight:800;letter-spacing:.02em";
    head.textContent = "⚠️ " + t[0];
    var body = document.createElement("div");
    body.style.cssText = "font-weight:500;margin-top:4px";
    body.textContent = t[1];
    box.appendChild(head);
    box.appendChild(body);
    document.body.insertBefore(box, document.body.firstChild);
  }

  function hide() {
    var b = document.getElementById(ID);
    if (b) b.parentNode.removeChild(b);
  }

  function check() {
    if (!window.fetch) return;
    fetch(URL_, { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (d && d.locked === true) show();
        else if (d && d.locked === false) hide();
        // anything else (null, error): leave the page as it is
      })
      .catch(function () {});
  }

  function start() { check(); setInterval(check, 60000); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
