import math

STOPS = {
    'Brotman Hall': (522, 479),
    'Engineering 1': (752, 462),
    'Engineering 2': (777, 444),
    'Engineering 3': (755, 410),
    'Engineering 4': (774, 410),
    'Hillside Commons': (329, 433),
    'Hillside Dining Hall': (286, 443),
    'Hillside Village': (310, 491),
    'Kinesiology': (620, 250),
    'Liberal Arts 1': (554, 814),
    'Library': (553, 857),
    'Psychology': (580, 695),
    'The Outpost Grill': (790, 500),
    'Vivian Engineering Center': (783, 465),
}

ROADS = [
    [(312, 77), (468, 78), (925, 75), (925, 401), (924, 555), (811, 555), (741, 554), (724, 608), (730, 640), (731, 700), (730, 955), (702, 955), (550, 958), (541, 953), (533, 935), (519, 929)],
    [(519, 929), (519, 870), (520, 829), (526, 801), (528, 770), (525, 750), (519, 726), (520, 627), (527, 576), (528, 535), (510, 522), (413, 521), (353, 521), (207, 521)],
    [(312, 77), (310, 229), (318, 267), (309, 309), (266, 384), (228, 449), (208, 488), (207, 521)],
    [(468, 78), (465, 189), (464, 284), (443, 322), (411, 377), (353, 521)],
    [(413, 521), (475, 477), (492, 452), (507, 439)],
    [(811, 555), (810, 388), (729, 386), (728, 410), (723, 414), (633, 413)],
]

GRAPH : dict[tuple[float, float], list[tuple[float, float]]]= {}
for road in ROADS:
    points = [road[0]]
    for p, q in zip(road, road[1:]):
        n = max(1, int(math.dist(p, q) // 25))
        points += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(1, n + 1)]
    for p, q in zip(points, points[1:]):
        GRAPH.setdefault(p, []).append(q)
        GRAPH.setdefault(q, []).append(p)

ON_ROAD = {name: min(GRAPH, key=lambda q: math.dist(p, q)) for name, p in STOPS.items()}

GROUPS = [
    ['Engineering 1', 'Engineering 3', 'Engineering 4'],
    ['Engineering 2', 'Vivian Engineering Center', 'The Outpost Grill'],
]
ICONS = {ON_ROAD[g[1]]: g for g in GROUPS}
ICONS.update({p: [n] for n, p in ON_ROAD.items() if not any(n in g for g in GROUPS)})

BLUE = '#2f80ed'
RED = '#e53935'