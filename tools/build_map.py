"""Draw the CSULB base map (static/campus_map.svg) from OpenStreetMap data.

The app does not use any online map service. This script runs once, offline,
and writes a plain SVG that the app serves as a static file. Stops and routes
are drawn on top at runtime by components/route_preview.py using the same
projection (components/map_projection.py).

Usage (from the project root, PowerShell):
    curl.exe -o campus.osm "https://api.openstreetmap.org/api/0.6/map?bbox=-118.124,33.772,-118.104,33.790"
    python tools/build_map.py campus.osm

To restyle the map, change STYLE below and re-run. Map data (c) OpenStreetMap
contributors, ODbL; the attribution is drawn on the map.
"""

import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from components.map_projection import HEIGHT, WIDTH, meters_per_unit, project  # noqa: E402
from data.mock_data import CAMPUS_BOUNDS, CAMPUS_OUTLINE  # noqa: E402

OUTPUT = ROOT / 'static' / 'campus_map.svg'
MPU = meters_per_unit()

# Colors and widths (widths in meters, converted to SVG units below)
STYLE = {
    'land': '#f3f1ec',
    'green': '#d4e8c4',
    'pitch': '#bfe0b0',
    'water': '#b5d6e3',
    'parking': '#e4e1dc',
    'pedestrian_area': '#ebe8e3',
    'building': '#d8cfc6',
    'building_edge': '#bfb2a6',
    'road_fill': '#ffffff',
    'road_edge': '#cfc8bd',
    'major_fill': '#fdf3d0',
    'major_edge': '#d9c88f',
    'footway': '#b9afa3',
    'label': '#5b5248',
    'outside_dim': '#ffffff',
    'outside_dim_opacity': 0.6,
}
ROAD_WIDTH_M = {
    'primary': 16, 'primary_link': 10, 'secondary': 14, 'secondary_link': 9,
    'tertiary': 12, 'tertiary_link': 8, 'unclassified': 9, 'residential': 9,
    'living_street': 8, 'service': 6,
}
FOOTWAY_WIDTH_M = 1.6
LABEL_MIN_AREA_M2 = 2500  # only label campus buildings at least this big

GREEN = {('leisure', 'park'), ('leisure', 'garden'), ('landuse', 'grass'), ('landuse', 'meadow'),
         ('landuse', 'recreation_ground'), ('leisure', 'recreation_ground'), ('natural', 'grassland'),
         ('natural', 'wood'), ('landuse', 'forest'), ('natural', 'scrub'), ('leisure', 'golf_course'),
         ('landuse', 'village_green')}
PITCH = {('leisure', 'pitch'), ('leisure', 'track'), ('leisure', 'stadium')}
FOOTWAYS = {'footway', 'path', 'pedestrian', 'cycleway', 'steps', 'track'}


def u(meters: float) -> float:
    return round(meters / MPU, 2)


def path_d(points, closed):
    pts = [project(lat, lng) for lat, lng in points]
    out, last = [], None
    for p in pts:
        if p != last:
            out.append(p)
            last = p
    if len(out) < 2:
        return ''
    d = 'M' + ' L'.join(f'{x:g} {y:g}' for x, y in out)
    return d + (' Z' if closed else '')


def area_m2(points):
    pts = [project(lat, lng) for lat, lng in points]
    a = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return abs(a) / 2 * MPU * MPU


def centroid(points):
    lats = [p[0] for p in points]
    lngs = [p[1] for p in points]
    return sum(lats) / len(lats), sum(lngs) / len(lngs)


def inside(point, ring):
    """Point-in-polygon (ray casting) on [lat, lng] rings."""
    lat, lng = point
    hit = False
    for (a_lat, a_lng), (b_lat, b_lng) in zip(ring, ring[1:] + ring[:1]):
        if (a_lat > lat) != (b_lat > lat):
            cross = a_lng + (lat - a_lat) / (b_lat - a_lat) * (b_lng - a_lng)
            if lng < cross:
                hit = not hit
    return hit


def join_rings(segments):
    """Join open way segments that share endpoints into closed rings (for multipolygons)."""
    rings, segs = [], [list(s) for s in segments if len(s) > 1]
    while segs:
        ring = segs.pop(0)
        changed = True
        while ring[0] != ring[-1] and changed:
            changed = False
            for i, s in enumerate(segs):
                if s[0] == ring[-1]:
                    ring += s[1:]
                elif s[-1] == ring[-1]:
                    ring += s[::-1][1:]
                elif s[-1] == ring[0]:
                    ring = s[:-1] + ring
                elif s[0] == ring[0]:
                    ring = s[::-1][:-1] + ring
                else:
                    continue
                segs.pop(i)
                changed = True
                break
        if ring[0] == ring[-1]:
            rings.append(ring)
    return rings


def classify(tags):
    if tags.get('building'):
        return 'building'
    if tags.get('amenity') == 'parking' or tags.get('parking') == 'surface':
        return 'parking'
    if tags.get('natural') == 'water' or tags.get('waterway') in ('riverbank', 'canal', 'stream', 'ditch', 'drain') \
            or tags.get('landuse') == 'reservoir':
        return 'water'
    pairs = set(tags.items())
    if pairs & PITCH:
        return 'pitch'
    if pairs & GREEN:
        return 'green'
    hw = tags.get('highway')
    if hw in FOOTWAYS and tags.get('area') == 'yes':
        return 'pedestrian_area'
    if hw in FOOTWAYS:
        return 'footway'
    if hw in ROAD_WIDTH_M:
        return 'road'
    return None


def main(osm_path):
    root = ET.parse(osm_path).getroot()
    nodes = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.iter('node')}
    ways = {}
    for w in root.iter('way'):
        ways[w.get('id')] = (
            [nodes[nd.get('ref')] for nd in w.iter('nd') if nd.get('ref') in nodes],
            {t.get('k'): t.get('v') for t in w.iter('tag')},
        )

    (south, west), (north, east) = CAMPUS_BOUNDS
    pad = 0.003

    def in_view(points):
        return any(south - pad <= la <= north + pad and west - pad <= ln <= east + pad for la, ln in points)

    layers = {k: [] for k in ('green', 'pitch', 'water', 'parking', 'pedestrian_area', 'footway',
                              'road', 'building')}
    labels = []

    def add_area(kind, rings, tags):
        rings = [r for r in rings if len(r) >= 4 and in_view(r)]
        if not rings:
            return
        d = ' '.join(path_d(r, True) for r in rings)
        layers[kind].append(d)
        name = tags.get('name')
        if kind == 'building' and name and area_m2(rings[0]) >= LABEL_MIN_AREA_M2 \
                and inside(centroid(rings[0]), CAMPUS_OUTLINE):
            labels.append((centroid(rings[0]), name))

    for points, tags in ways.values():
        kind = classify(tags)
        if not kind or not in_view(points):
            continue
        closed = len(points) > 3 and points[0] == points[-1]
        if kind in ('road', 'footway'):
            if kind == 'road' and tags.get('area') == 'yes':
                continue
            width = ROAD_WIDTH_M.get(tags.get('highway'), 0)
            layers[kind].append((tags.get('highway'), width, path_d(points, False)))
        elif closed:
            add_area(kind, [points], tags)

    for rel in root.iter('relation'):
        tags = {t.get('k'): t.get('v') for t in rel.iter('tag')}
        kind = classify(tags)
        if tags.get('type') != 'multipolygon' or kind not in ('building', 'green', 'pitch', 'water', 'parking'):
            continue
        outers = [ways[m.get('ref')][0] for m in rel.iter('member')
                  if m.get('type') == 'way' and m.get('role') in ('outer', '') and m.get('ref') in ways]
        add_area(kind, join_rings(outers), tags)

    s = STYLE
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="Map of the CSULB campus">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{s["land"]}"/>',
    ]
    for kind in ('green', 'pitch', 'water', 'parking', 'pedestrian_area'):
        if layers[kind]:
            out.append(f'<path fill="{s[kind]}" fill-rule="evenodd" d="{" ".join(layers[kind])}"/>')

    out.append(f'<path fill="none" stroke="{s["footway"]}" stroke-width="{u(FOOTWAY_WIDTH_M)}" '
               f'stroke-dasharray="{u(3)} {u(2)}" stroke-linecap="round" '
               f'd="{" ".join(d for _, _, d in layers["footway"])}"/>')

    # Roads: draw all edges (casings) first, then fills, widest last so junctions look clean
    roads = sorted(layers['road'], key=lambda r: r[1])
    for part in ('edge', 'fill'):
        by_width = {}
        for hw, width, d in roads:
            major = hw.startswith(('primary', 'secondary', 'tertiary'))
            by_width.setdefault((width, major), []).append(d)
        for (width, major), ds in sorted(by_width.items()):
            color = s['major_' + part] if major else s['road_' + part]
            w = u(width) + (u(2) if part == 'edge' else 0)
            out.append(f'<path fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
                       f'stroke-linejoin="round" d="{" ".join(ds)}"/>')

    out.append(f'<path fill="{s["building"]}" stroke="{s["building_edge"]}" stroke-width="0.6" '
               f'fill-rule="evenodd" d="{" ".join(layers["building"])}"/>')

    # Dim everything outside campus: a full-map rectangle with the campus cut out (no outline)
    hole = path_d(CAMPUS_OUTLINE, True)
    out.append(f'<path fill="{s["outside_dim"]}" fill-opacity="{s["outside_dim_opacity"]}" fill-rule="evenodd" '
               f'd="M-10 -10 L{WIDTH + 10} -10 L{WIDTH + 10} {HEIGHT + 10} L-10 {HEIGHT + 10} Z {hole}"/>')

    out.append(f'<g font-family="Arial, Helvetica, sans-serif" font-size="9" fill="{s["label"]}" '
               f'text-anchor="middle" paint-order="stroke" stroke="#ffffff" stroke-width="2.5">')
    for (lat, lng), name in sorted(labels, key=lambda l: l[1]):
        x, y = project(lat, lng)
        out.append(f'<text x="{x}" y="{y}">{name.replace("&", "&amp;")}</text>')
    out.append('</g>')

    out.append(f'<text x="{WIDTH - 6}" y="{HEIGHT - 6}" font-family="Arial, sans-serif" font-size="10" '
               f'fill="#555" text-anchor="end">Map data &#169; OpenStreetMap contributors</text>')
    out.append('</svg>')

    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text('\n'.join(out), encoding='utf-8')
    counts = {k: len(v) for k, v in layers.items()}
    print(f'{counts}, labels: {len(labels)}')
    print(f'Wrote {OUTPUT} ({OUTPUT.stat().st_size // 1024} KB, {WIDTH}x{HEIGHT})')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
