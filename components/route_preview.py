"""Self-drawn CSULB route preview.

No online map service: the base map is static/campus_map.svg (built offline by
tools/build_map.py from OpenStreetMap data), and this module draws the stops
and the route on top as SVG, using the same projection. Everything outside the
campus is dimmed in the base map; stops that are not part of the trip are
dimmed here.
"""

import math
from html import escape

from nicegui import ui

from components.map_projection import HEIGHT, WIDTH, project
from data import mock_data
from data.route_paths import ROUTE_PATHS

BASE_MAP_URL = '/static/campus_map.svg'
VIEW_PADDING = 20  # SVG units of breathing room around the campus outline

COLORS = {
    'route': '#3563e9',
    'route_casing': '#ffffff',
    'walk': '#5d6784',
    'pickup': '#3563e9',
    'dropoff': '#18213b',
    'stop': '#3a4562',
}


def _length_m(points) -> float:
    total = 0.0
    for (lat1, lng1), (lat2, lng2) in zip(points, points[1:]):
        dy = (lat2 - lat1) * 110540
        dx = (lng2 - lng1) * 111320 * math.cos(math.radians(lat1))
        total += math.hypot(dx, dy)
    return total


def _campus_view_box() -> str:
    """Crop the drawing to the campus outline so the school fills the frame."""
    xs, ys = zip(*(project(lat, lng) for lat, lng in mock_data.CAMPUS_OUTLINE))
    x0, y0 = max(0, min(xs) - VIEW_PADDING), max(0, min(ys) - VIEW_PADDING)
    x1, y1 = min(WIDTH, max(xs) + VIEW_PADDING), min(HEIGHT, max(ys) + VIEW_PADDING)
    return f'{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}'


def _points(latlngs) -> str:
    return ' '.join('{:g},{:g}'.format(*project(lat, lng)) for lat, lng in latlngs)


def _overlaps(a, b, gap=4):
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def _place_labels(labels, markers, view):
    """Put each label next to its marker without covering another label or marker.

    labels: dicts with x, y, r (marker radius), text, size, weight, color; earlier labels win.
    markers: (x, y, r) circles labels must avoid. view: (x0, y0, x1, y1) to stay inside.
    Tries above, below, right, then left of the marker; falls back to above.
    """
    taken = [(x - r, y - r, x + r, y + r) for x, y, r in markers]
    out = []
    for lb in labels:
        x, y, r, size = lb['x'], lb['y'], lb['r'], lb['size']
        w = len(lb['text']) * size * (0.6 if lb['weight'] == 'bold' else 0.55)
        h = size
        pad = r + 6
        options = [  # (anchor, text x, baseline y, bbox)
            ('middle', x, y - pad, (x - w / 2, y - pad - h * 0.8, x + w / 2, y - pad + h * 0.2)),
            ('middle', x, y + pad + h * 0.8, (x - w / 2, y + pad, x + w / 2, y + pad + h)),
            ('start', x + pad, y + h * 0.35, (x + pad, y - h * 0.5, x + pad + w, y + h * 0.5)),
            ('end', x - pad, y + h * 0.35, (x - pad - w, y - h * 0.5, x - pad, y + h * 0.5)),
        ]
        inside = [o for o in options if o[3][0] >= view[0] and o[3][2] <= view[2]
                  and o[3][1] >= view[1] and o[3][3] <= view[3]] or options
        anchor, tx, ty, box = next((o for o in inside if not any(_overlaps(o[3], t) for t in taken)), inside[0])
        taken.append(box)
        out.append(f'<text x="{tx:g}" y="{ty:g}" font-size="{size}" font-weight="{lb["weight"]}" '
                   f'fill="{lb["color"]}" text-anchor="{anchor}" paint-order="stroke" stroke="#ffffff" '
                   f'stroke-width="6" stroke-linejoin="round">{escape(lb["text"])}</text>')
    return out


def _map_svg(pickup, destination, has_route, road_path, summary) -> str:
    stops = mock_data.STOPS
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_campus_view_box()}" '
        f'role="img" aria-label="{escape(summary)}" style="width:100%;height:auto;display:block" '
        f'font-family="Inter, Segoe UI, Arial, sans-serif">',
        f'<image href="{BASE_MAP_URL}" x="0" y="0" width="{WIDTH}" height="{HEIGHT}"/>',
    ]

    if road_path:
        # Short walk between each stop and the curb, then the road route (with a white casing)
        for name, curb in ((pickup, road_path[0]), (destination, road_path[-1])):
            stop = stops[name]
            parts.append(f'<polyline points="{_points([(stop["lat"], stop["lng"]), curb])}" fill="none" '
                         f'stroke="{COLORS["walk"]}" stroke-width="4" stroke-dasharray="2 8" stroke-linecap="round"/>')
        pts = _points(road_path)
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS["route_casing"]}" stroke-width="14" '
                     f'stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{COLORS["route"]}" stroke-width="8" '
                     f'stroke-linecap="round" stroke-linejoin="round"/>')
    elif has_route:
        # Fallback if a stop pair has no precomputed road path yet
        a, b = stops[pickup], stops[destination]
        parts.append(f'<polyline points="{_points([(a["lat"], a["lng"]), (b["lat"], b["lng"])])}" fill="none" '
                     f'stroke="{COLORS["route"]}" stroke-width="7" stroke-dasharray="16 12"/>')

    markers, labels = [], []

    # Other stops: shown with names before a route is chosen, dimmed once one is
    for name, stop in stops.items():
        if name in (pickup, destination):
            continue
        x, y = project(stop['lat'], stop['lng'])
        opacity = 0.35 if has_route else 1
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="#ffffff" opacity="{opacity}" '
                     f'stroke="{COLORS["stop"]}" stroke-width="4"/>')
        markers.append((x, y, 11))
        if not has_route:
            labels.append(dict(x=x, y=y, r=9, text=name, size=18, weight='normal', color=COLORS['stop']))

    # Pickup and drop-off markers; their labels are placed first so they get the best spots
    key_labels = []
    for role, name, color in (('Pickup', pickup, COLORS['pickup']), ('Drop-off', destination, COLORS['dropoff'])):
        if name not in stops or (role == 'Drop-off' and name == pickup):
            continue
        x, y = project(stops[name]['lat'], stops[name]['lng'])
        parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="15" fill="{color}" stroke="#ffffff" stroke-width="5"/>')
        parts.append(f'<text x="{x:g}" y="{y + 6:g}" font-size="17" font-weight="bold" fill="#ffffff" '
                     f'text-anchor="middle">{role[0]}</text>')
        markers.append((x, y, 18))
        key_labels.append(dict(x=x, y=y, r=18, text=f'{role}: {name}', size=22, weight='bold',
                               color='#18213b'))

    view = [float(v) for v in _campus_view_box().split()]
    parts += _place_labels(key_labels + labels, markers, (view[0], view[1], view[0] + view[2], view[1] + view[3]))
    parts.append('</svg>')
    return ''.join(parts)


def route_preview(pickup: str | None, destination: str | None, shuttle: str | None = None,
                  bay: str | None = None) -> None:
    """CSULB map with the pickup and drop-off stops and the road route between them.

    The route follows campus roads (precomputed offline by tools/build_routes.py
    into data/route_paths.py). It is a shortest drivable path, not live shuttle
    routing. A text summary is always shown next to the map so the map is never
    required.
    """
    stops = mock_data.STOPS
    has_route = bool(pickup and destination and pickup != destination and pickup in stops and destination in stops)
    road_path = ROUTE_PATHS.get((pickup, destination)) if has_route else None

    with ui.column().classes('route-preview w-full').props('role=group aria-label="Campus route preview"'):
        ui.label('Route preview').classes('card-title')

        # Text alternative (always visible)
        if not pickup or not destination:
            summary = 'Map of the CSULB campus showing all shuttle stops.'
            ui.label(
                'Choose a pickup location and a destination. Both stops will be marked on the '
                'campus map with the shuttle route between them.'
            ).classes('route-empty small')
        elif not has_route:
            summary = 'Map of the CSULB campus showing all shuttle stops.'
            ui.label('Pickup and destination are the same stop. Choose a different destination '
                     'to see a route.').classes('route-empty small')
        else:
            pickup_text = f'{pickup} ({bay})' if bay else pickup
            summary = f'Map of the CSULB campus. Pickup: {pickup_text}. Drop-off: {destination}.'
            ui.label(f'Pickup: {pickup_text}. Drop-off: {destination}.'
                     + (f' Shuttle {shuttle}.' if shuttle else '')).classes('font-semibold')
            if road_path:
                ui.label(f'Shuttle route by road: about {_length_m(road_path) / 1000:.1f} km.').classes('small muted')

        ui.html(_map_svg(pickup, destination, has_route, road_path, summary), sanitize=False) \
            .classes('w-full map-frame')

        ui.label('Simulated route: the blue line follows campus roads but is not live shuttle tracking. '
                 'Dotted lines show the short walk between a stop and the curb. '
                 'Map data from OpenStreetMap; areas outside campus are dimmed.') \
            .classes('small muted')
