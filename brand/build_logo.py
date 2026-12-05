# -*- coding: utf-8 -*-
"""Generate the logo SVG masters from real geography.

Run from the repo root:
    python3 brand/build_logo.py path/to/ne_50m_admin_0_countries.geojson
    python3 brand/render.py

Source data: Natural Earth 1:50m admin-0 countries (public domain),
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson
It is ~3 MB and is deliberately NOT committed: the SVGs this script
writes are committed, so the site never needs the data, and anyone who
wants to change the mark can fetch it once.

Why this exists. The previous mark's "sea" was a blob traced off an old
raster (the deleted brand/extract_landmass.py). It had no correct shape
because it was never geography to begin with, only a vectorised smudge of
someone else's pixels. Every coastline here comes from Natural Earth
through one stated projection, so the shapes are right and can be
re-derived instead of hand-nudged.

Design (owner's pick, 2026-12-05): Estonia, Latvia and Lithuania in the
brand teal, centred, on a dark badge with a little of the sea around
them: the Gulf of Finland to the north, the Gulf of Riga, open Baltic to
the west.

Why teal and not yellow. Yellow/gold was the first suggestion and was
rejected on measurement, not taste: the site's WATCH colour is #D9A548
and the readout's Baltic silhouette turns that colour at WATCH. A gold
three-states logo beside it would read as "permanently on WATCH". Teal
is not a level colour. (It is nearer the OK green than sand would have
been; the owner chose it knowingly.)

Projection: equirectangular, x scaled by cos(centre latitude). At this
extent (about 8 degrees of latitude) the distortion is invisible, and
a simple projection keeps the script short and auditable.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

STATES = {"EST", "LVA", "LTU"}
TEAL, SEA, LAND, RIM = "#4FB3AE", "#33495A", "#0E141C", "#1E2831"
C = 128.0                     # all masters use a 256 canvas


class Projection:
    def __init__(self, lon0, lat0, scale):
        self.lon0, self.lat0, self.s = lon0, lat0, scale
        self.k = math.cos(math.radians(lat0))

    def __call__(self, lon, lat):
        return (C + (lon - self.lon0) * self.k * self.s, C - (lat - self.lat0) * self.s)


def disc(r, n=256):
    pts = [(C + r * math.cos(2 * math.pi * i / n), C + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return pts                # counter-clockwise on screen: interior on the left


def clip(subject, clipper):
    """Sutherland-Hodgman against a convex clipper. Good enough here: the
    clipper is a disc, and a concave coastline clipped by a convex shape
    only ever produces extra collinear edges along the rim, which the
    fill hides because the rim is drawn on top."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def cross(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = subject
    for i in range(len(clipper)):
        a, b = clipper[i], clipper[(i + 1) % len(clipper)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(cross(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(cross(s, e, a, b))
            s = e
    return out


def rdp(pts, eps):
    """Douglas-Peucker. eps is in canvas units, so each master picks the
    detail it can actually show: the favicon cut uses a much coarser eps
    because sub-pixel wiggles at 16px only add noise."""
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    best, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        p = pts[i]
        d = abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / n if n else math.hypot(p[0] - a[0], p[1] - a[1])
        if d > best:
            best, idx = d, i
    if best <= eps:
        return [a, b]
    return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)


def area(r):
    return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2


def rings(features, proj, radius, eps, min_area):
    """(is_baltic_state, ring) for every outer ring that lands in the disc.
    Holes are ignored: none of the countries in frame has an inland hole
    big enough to see at this scale."""
    clipper = disc(radius)
    out = []
    for f in features:
        code = f["properties"]["ADM0_A3"]
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            lons = [p[0] for p in poly[0]]
            lats = [p[1] for p in poly[0]]
            if max(lons) < 5 or min(lons) > 40 or max(lats) < 48 or min(lats) > 70:
                continue
            r = clip([proj(*p) for p in poly[0]], clipper)
            if len(r) < 3 or area(r) < min_area:
                continue
            r = rdp(r + [r[0]], eps)[:-1]
            if len(r) >= 3:
                out.append((code in STATES, r))
    return out


def d(rs):
    return "".join("M" + " ".join("%.1f,%.1f" % p for p in r) + "Z" for r in rs)


def mark(features, radius=126):
    """The badge contents on a 256 canvas, as a fragment (no <svg>)."""
    proj = Projection(24.6, 56.8, 21)
    rs = rings(features, proj, radius, eps=0.45, min_area=3.0)
    other = [r for s, r in rs if not s]
    states = [r for s, r in rs if s]
    return (
        '<circle cx="128" cy="128" r="%d" fill="%s"/>\n' % (radius, SEA)
        # The same-colour stroke welds neighbouring countries together:
        # without it, anti-aliasing leaves hairline seams along the
        # Poland/Belarus/Russia borders, which are not meant to be seen.
        + '<path fill="%s" stroke="%s" stroke-width="1.2" stroke-linejoin="round" d="%s"/>\n' % (LAND, LAND, d(other))
        # The dark stroke between the states draws their borders; it is
        # the one internal line in the mark, and it is what makes the
        # shape read as three countries rather than one landmass.
        + '<path fill="%s" stroke="%s" stroke-width="1.8" stroke-linejoin="round" d="%s"/>\n' % (TEAL, LAND, d(states))
        + '<circle cx="128" cy="128" r="%d" fill="none" stroke="%s" stroke-width="3"/>\n' % (radius, RIM)
    )


def centroid(rings_):
    """True area centroid of a set of rings (shoelace), not the mean of
    their vertices: vertex means drift toward wherever the coastline is
    most detailed, which measured 3.5px off on the favicon cut."""
    A = cx = cy = 0.0
    for r in rings_:
        for i in range(len(r)):
            (x0, y0), (x1, y1) = r[i - 1], r[i]
            c = x0 * y1 - x1 * y0
            A += c
            cx += (x0 + x1) * c
            cy += (y0 + y1) * c
    return cx / (3 * A), cy / (3 * A)


def _state_points(features, proj):
    """Projected outer-ring points of the three states, unclipped."""
    pts = []
    for f in features:
        if f["properties"]["ADM0_A3"] not in STATES:
            continue
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = [proj(*p) for p in poly[0]]
            if len(ring) >= 3 and area(ring) >= 1.0:   # skips specks of islands
                pts.append(ring)
    return pts


def fitted_projection(features, fill_radius):
    """A projection that puts the three states' area centroid exactly on
    the canvas centre and scales them so the farthest point sits at
    `fill_radius`.

    Why derived and not hand-set: the first favicon cut used a hand-picked
    centre (24.4E 57.0N) and its teal mass landed 7-8px right of and below
    centre on 256 (3%), which reads as off-centre at 16px. That was the
    owner's review finding, confirmed by measurement on 2026-12-05.
    Deriving the centre from the geometry makes it centred by
    construction, and stays so if the data or the zoom ever changes."""
    proj = Projection(24.6, 56.8, 20)
    for _ in range(4):                     # converges in 2; 4 is margin
        cx, cy = centroid(_state_points(features, proj))
        lon0 = proj.lon0 + (cx - C) / (proj.k * proj.s)
        lat0 = proj.lat0 - (cy - C) / proj.s
        proj = Projection(lon0, lat0, proj.s)
        far = max(math.hypot(p[0] - C, p[1] - C) for r in _state_points(features, proj) for p in r)
        proj = Projection(lon0, lat0, proj.s * fill_radius / far)
    return proj


def small_mark(features):
    """Favicon cut for 16-32px. Measured on 2026-12-05: at 16px the full
    mark's islands and internal borders are sub-pixel and turn to mush.
    This cut zooms in, drops the borders, and keeps only what survives:
    a teal landmass with the sea to its west and the Gulf of Riga notch.
    Centre and zoom come from fitted_projection(): the states fill the
    disc to 112 of its 128 radius, so no part of them is clipped and the
    teal is as large as it can be while still reading as a coastline."""
    proj = fitted_projection(features, 112)
    rs = rings(features, proj, 128, eps=1.6, min_area=40.0)
    other = [r for s, r in rs if not s]
    states = [r for s, r in rs if s]
    return (
        '<circle cx="128" cy="128" r="127" fill="%s"/>\n' % SEA
        + '<path fill="%s" stroke="%s" stroke-width="2" d="%s"/>\n' % (LAND, LAND, d(other))
        + '<path fill="%s" stroke="%s" stroke-width="3" stroke-linejoin="round" d="%s"/>\n' % (TEAL, TEAL, d(states))
    )


HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256"\n'
        '     role="img" aria-label="Baltic Signal Monitor">\n  <title>Baltic Signal Monitor</title>\n')
NOTE = ("  <!-- GENERATED by brand/build_logo.py from Natural Earth (public domain).\n"
        "       Edit the script, not this file. %s -->\n")


def write(name, body):
    with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
        f.write(body)
    print("wrote brand/%s (%d bytes)" % (name, len(body)))


def main(ne_path):
    with open(ne_path, encoding="utf-8") as f:
        features = json.load(f)["features"]
    m = mark(features)
    write("logo.svg", HEAD + NOTE % "Full mark, 64px and up." + m + "</svg>\n")
    write("logo-small.svg", HEAD + NOTE % "Favicon cut, 16-32px only." + small_mark(features) + "</svg>\n")
    # Android crops launcher icons to the device's shape and only promises
    # the middle 80% survives, so the badge sits inside that safe zone on
    # a full-bleed square of the land colour.
    write("logo-maskable.svg", HEAD + NOTE % "Maskable cut: mark in the 80% safe zone."
          + '<rect width="256" height="256" fill="%s"/>\n' % LAND
          + '<g transform="translate(128 128) scale(0.78) translate(-128 -128)">\n' + m + "</g>\n</svg>\n")
    # The social card keeps its hand-set type; only the block between the
    # markers is regenerated, so wording changes there survive a rebuild.
    og = os.path.join(HERE, "og-image.svg")
    src = open(og, encoding="utf-8").read()
    new, n = re.subn(r"(<!-- MARK:BEGIN -->\n).*?(<!-- MARK:END -->)",
                     lambda mo: mo.group(1) + '<g transform="translate(93 122) scale(1.508)">\n' + m + "</g>\n" + mo.group(2),
                     src, flags=re.S)
    if n != 1:
        raise SystemExit("og-image.svg: expected exactly one MARK:BEGIN/END block, found %d" % n)
    write("og-image.svg", new)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
