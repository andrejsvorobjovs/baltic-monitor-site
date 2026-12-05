// Service worker for Baltic Signal Monitor browser alerts.
// Only handles push display + click routing — no caching/offline logic,
// this site has no need for it.

// Only ever open a page on this site. The sender (notify.js) already
// restricts url to the site, and push payloads are encrypted to this
// browser, so this is defence in depth (2026-12-05 audit): if the push
// backend or its secret were ever abused, a notification still cannot
// send a click to a phishing page or a javascript: URL.
var SITE_ORIGIN = "https://balticsignalmonitor.com";
var SITE_FALLBACK = SITE_ORIGIN + "/#status";
function siteUrl(u) {
  if (typeof u !== "string" || !u) return SITE_FALLBACK;
  try {
    var parsed = new URL(u, SITE_ORIGIN);
    return parsed.origin === SITE_ORIGIN ? parsed.href : SITE_FALLBACK;
  } catch (e) {
    return SITE_FALLBACK;
  }
}

self.addEventListener("push", function (event) {
  var data = {};
  try {
    data = event.data ? event.data.json() : {};
  } catch (e) {
    data = {};
  }
  var title = data.title || "Baltic Signal Monitor";
  var body = data.body || "";
  var url = siteUrl(data.url);

  event.waitUntil(
    self.registration.showNotification(title, {
      body: body,
      icon: "/icon-192.png?v=2",  // versioned with the 2026-12-05 logo so no cached old icon is reused
      data: { url: url },
    })
  );
});

self.addEventListener("notificationclick", function (event) {
  event.notification.close();
  var url = siteUrl(event.notification.data && event.notification.data.url);

  event.waitUntil(
    clients.matchAll({ type: "window" }).then(function (clientList) {
      // Compare origin only, not the full URL (which includes "#status") —
      // an exact match almost never happens since most open tabs sit at
      // the plain page URL without that fragment, so this used to open a
      // new tab on every click even when the site was already open.
      var targetOrigin = new URL(url).origin;
      for (var i = 0; i < clientList.length; i++) {
        var client = clientList[i];
        if (new URL(client.url).origin === targetOrigin && "focus" in client) {
          return client.focus().then(function (focused) {
            if ("navigate" in focused) return focused.navigate(url);
            return focused;
          });
        }
      }
      if (clients.openWindow) {
        return clients.openWindow(url);
      }
    })
  );
});
