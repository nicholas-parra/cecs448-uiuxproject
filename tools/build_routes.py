"""Precompute road-following shuttle paths between every pair of demo stops.

The app never calls a routing service. This script runs once, offline, over an
OpenStreetMap extract of the CSULB area and writes data/route_paths.py, which
the map reads. Re-run it after moving a stop in data/mock_data.py.

Usage (from the project root, PowerShell):
    curl.exe -o campus.osm "https://api.openstreetmap.org/api/0.6/map?bbox=-118.124,33.772,-118.104,33.790"
    python tools/build_routes.py campus.osm

Do not commit campus.osm (it is large and listed in .gitignore).
Map data (c) OpenStreetMap contributors, ODbL.
"""

import heapq
import math
import pprint
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data import mock_data  # noqa: E402

# Roads a campus shuttle can drive on. Campus roads are often tagged "service"
# with private access; the shuttle is a campus vehicle, so those are allowed.
DRIVABLE = {
    'primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link',
    'unclassified', 'residential', 'living_street', 'service',
}
EXCLUDED_SERVICE = {'parking_aisle', 'drive-through', 'emergency_access'}

OUTPUT = Path(__file__).resolve().parent.parent / 'data' / 'route_paths.py'


def distance_m(a, b):
    lat1, lng1, lat2, lng2 = map(math.radians, (*a, *b))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(h))


def load_graph(osm_path):
    root = ET.parse(osm_path).getroot()
    nodes = {n.get('id'): (float(n.get('lat')), float(n.get('lon'))) for n in root.iter('node')}
    graph = {}

    def add_edge(a, b):
        graph.setdefault(a, []).append((b, distance_m(nodes[a], nodes[b])))
        graph.setdefault(b, graph.get(b, []))

    for way in root.iter('way'):
        tags = {t.get('k'): t.get('v') for t in way.iter('tag')}
        if tags.get('highway') not in DRIVABLE or tags.get('service') in EXCLUDED_SERVICE:
            continue
        if tags.get('access') == 'no' or tags.get('motor_vehicle') == 'no':
            continue
        refs = [nd.get('ref') for nd in way.iter('nd') if nd.get('ref') in nodes]
        oneway = tags.get('oneway')
        for a, b in zip(refs, refs[1:]):
            if oneway == '-1':
                add_edge(b, a)
            else:
                add_edge(a, b)
                if oneway != 'yes':
                    add_edge(b, a)
    return nodes, graph


def largest_component(graph):
    """Keep stops off tiny disconnected road fragments."""
    undirected = {}
    for a, edges in graph.items():
        for b, _ in edges:
            undirected.setdefault(a, set()).add(b)
            undirected.setdefault(b, set()).add(a)
    best, seen = set(), set()
    for start in undirected:
        if start in seen:
            continue
        comp, stack = set(), [start]
        while stack:
            n = stack.pop()
            if n in comp:
                continue
            comp.add(n)
            stack.extend(undirected[n] - comp)
        seen |= comp
        if len(comp) > len(best):
            best = comp
    return best


def shortest_path(graph, start, goal):
    queue, best, previous = [(0.0, start)], {start: 0.0}, {}
    while queue:
        dist, node = heapq.heappop(queue)
        if node == goal:
            break
        if dist > best.get(node, math.inf):
            continue
        for nxt, length in graph.get(node, []):
            nd = dist + length
            if nd < best.get(nxt, math.inf):
                best[nxt], previous[nxt] = nd, node
                heapq.heappush(queue, (nd, nxt))
    if goal not in best:
        return None, math.inf
    path = [goal]
    while path[-1] != start:
        path.append(previous[path[-1]])
    return path[::-1], best[goal]


def simplify(points, tolerance_m=3.0):
    """Ramer-Douglas-Peucker: drop points that sit within tolerance_m of a straight segment."""
    if len(points) < 3:
        return points

    def offset_m(p, a, b):  # distance from p to segment a-b, in a local flat approximation
        k = 111320 * math.cos(math.radians(a[0]))
        ax, ay, bx, by, px, py = a[1] * k, a[0] * 110540, b[1] * k, b[0] * 110540, p[1] * k, p[0] * 110540
        dx, dy = bx - ax, by - ay
        t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

    index, worst = 0, 0.0
    for i in range(1, len(points) - 1):
        d = offset_m(points[i], points[0], points[-1])
        if d > worst:
            index, worst = i, d
    if worst <= tolerance_m:
        return [points[0], points[-1]]
    return simplify(points[:index + 1], tolerance_m)[:-1] + simplify(points[index:], tolerance_m)


def path_length_m(points):
    return sum(distance_m(a, b) for a, b in zip(points, points[1:]))


def main(osm_path):
    nodes, graph = load_graph(osm_path)
    component = largest_component(graph)
    snapped, paths, report = {}, {}, []

    for name, stop in mock_data.STOPS.items():
        point = (stop['lat'], stop['lng'])
        snapped[name] = min(component, key=lambda n: distance_m(point, nodes[n]))

    for a in mock_data.STOPS:
        for b in mock_data.STOPS:
            if a == b:
                continue
            path, length = shortest_path(graph, snapped[a], snapped[b])
            if path is None:
                raise SystemExit(f'No drivable path from {a} to {b}')
            points = simplify([nodes[n] for n in path])
            paths[(a, b)] = [[round(lat, 6), round(lng, 6)] for lat, lng in points]
            report.append(f'{a} -> {b}: {length:.0f} m, {len(path)} -> {len(points)} points')

    curb = {name: [round(nodes[n][0], 6), round(nodes[n][1], 6)] for name, n in snapped.items()}
    for name in mock_data.STOPS:
        gap = distance_m((mock_data.STOPS[name]['lat'], mock_data.STOPS[name]['lng']), tuple(curb[name]))
        report.append(f'{name}: nearest road point {gap:.0f} m from the stop marker')

    OUTPUT.write_text(
        '"""Road-following shuttle paths between demo stops. GENERATED - do not edit by hand.\n\n'
        'Built by tools/build_routes.py from OpenStreetMap data\n'
        '((c) OpenStreetMap contributors, ODbL). Shortest drivable path on campus\n'
        'roads; not real shuttle routing.\n"""\n\n'
        '# Stop name -> [lat, lng] of the nearest road point (where the path starts/ends)\n'
        f'CURB_POINTS = {pprint.pformat(curb, width=100)}\n\n'
        '# (pickup, destination) -> list of [lat, lng] along the roads\n'
        f'ROUTE_PATHS = {pprint.pformat(paths, width=100, compact=True)}\n',
        encoding='utf-8',
    )
    print('\n'.join(report))
    print(f'Wrote {OUTPUT}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
