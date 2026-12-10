# -*- coding: utf-8 -*-
"""One Content-Security-Policy for every page of the site, and a check.

    python3 tools/csp.py          # insert or update the policy in every page
    python3 tools/csp.py --check  # exit 1 if any page lacks it or differs

Why a <meta> tag: GitHub Pages cannot send response headers, so the policy
has to live in the page. A <meta> CSP cannot carry frame-ancestors or a
report URI, and it only governs what comes AFTER it, so it is inserted
directly after <meta charset>, before any script or stylesheet.

Why these origins and no others (measured 2026-12-10: every page loaded in
Chromium and every request's origin and type recorded, plus every URL in
the site's own JS):
  * 'self'                          pages, status/chart/map/ladder JSON,
                                    fonts, images, push.js, lockdown.js, sw.js
  * baltic-monitor-push.vercel.app  live status, lockdown state, subscribe
                                    (fetch, so connect-src only)
  * unpkg.com                       Leaflet + markercluster on /map/, pinned
                                    versions with SRI integrity hashes
  * *.tile.openstreetmap.org        map tiles (a., b., c. subdomains)
  * data:                           small inline images (Leaflet CSS)
'unsafe-inline' stays for scripts and styles: every page carries inline
<script> and style blocks, and hashing each would make every text edit a
CSP edit. What the policy still buys: no script, frame, plugin or fetch to
any origin not listed, so an injected <script src> or a stolen-data fetch
to a foreign host is refused, and <base> cannot be hijacked.

Deliberately NOT allowed: static.cloudflareinsights.com. Cloudflare sits in
front of the site and injects its Web Analytics beacon into every page,
while the privacy page promises "no analytics". Leaving it out of
script-src means browsers refuse to run it, which keeps that promise true
whatever the Cloudflare dashboard says (the owner should also switch it off
there). The browser logs one CSP refusal for it; that is expected.

The pages under ru/ are generated from lv/ by ru_index.py and
ru_subpages.py, and /ladder/ pages by ladder_pages.py; the first two copy
the <head> from lv/, the third has the tag in its template. Run this tool
AFTER any generator, and --check before shipping.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' https://unpkg.com",
    "style-src 'self' 'unsafe-inline' https://unpkg.com",
    "img-src 'self' data: https://*.tile.openstreetmap.org",
    "font-src 'self'",
    "connect-src 'self' https://baltic-monitor-push.vercel.app",
    "worker-src 'self'",
    "manifest-src 'self'",
    "frame-src 'none'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "upgrade-insecure-requests",
])
TAG = '<meta http-equiv="Content-Security-Policy" content="%s">' % CSP
TAG_RE = re.compile(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?')
CHARSET_RE = re.compile(r'(<meta charset="[^"]*">\n?)', re.I)

# A search-engine verification stub, not a page anyone reads.
SKIP = {"google8c8e992d0d9d5b81.html"}


def pages():
    out = subprocess.run(["git", "ls-files", "*.html"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    return [p for p in out.split() if not p.startswith(".claude/")
            and os.path.basename(p) not in SKIP]


def apply(html):
    html = TAG_RE.sub("", html)
    if not CHARSET_RE.search(html):
        raise ValueError("no <meta charset>")
    return CHARSET_RE.sub(lambda m: m.group(1) + TAG + "\n", html, count=1)


def check(html):
    tags = TAG_RE.findall(html)
    if len(tags) != 1 or tags[0].rstrip("\n") != TAG:
        return "missing, duplicated or different policy"
    m = CHARSET_RE.search(html)
    if not m or html.index(TAG) != m.end():
        return "policy is not directly after <meta charset>"
    first_script = html.find("<script")
    if first_script != -1 and first_script < html.index(TAG):
        return "a script comes before the policy"
    return None


def main():
    bad = 0
    for p in pages():
        path = os.path.join(ROOT, p)
        html = open(path, encoding="utf-8").read()
        if "--check" in sys.argv:
            err = check(html)
            if err:
                print("CSP %s: %s" % (p, err))
                bad += 1
        else:
            new = apply(html)
            if new != html:
                open(path, "w", encoding="utf-8").write(new)
                print("CSP written: %s" % p)
    if "--check" in sys.argv:
        print("csp: %d pages checked, %d bad" % (len(pages()), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
