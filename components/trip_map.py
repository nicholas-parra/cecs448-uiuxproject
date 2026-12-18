import heapq
from nicegui import ui
from mock.map_data import *

class TripMap:
    def __init__(self, start=None, destination=None, pickup=None, shuttle=None, on_click=None):
        self.on_click = on_click
        if on_click:
            ui.on('stop', self.click)
        with ui.element('div').classes('w-full lg:flex-1 max-w-[640px] h-fit mx-auto relative rounded-xl overflow-hidden') \
                .style('border: 1px solid var(--solo-border); box-shadow: 0 2px 6px rgba(20, 36, 72, .05)'):
            if on_click:
                ui.label('Tap a shuttle stop to set your location or destination').classes('sm:hidden text-center font-medium py-2 px-3').style('border-bottom: 1px solid var(--solo-border)')
            self.map = ui.html(sanitize=False).classes('w-full trip-map')
            ui.html(self.legend(), sanitize=False).classes('w-[100px] absolute bottom-0 left-0 sm:hidden')
            ui.html(self.legend(bool(on_click)), sanitize=False).classes('w-[190px] absolute bottom-0 left-0 max-sm:hidden')
            self.bubble = ui.card().classes('absolute w-max p-3 gap-2 rounded-lg shadow-lg').style('border: 1px solid var(--solo-border)')
        self.update(start, destination, pickup, shuttle)

    def click(self, e):
        names = ICONS.get(tuple(e.args)) if e.args else None
        self.bubble.set_visibility(bool(names))
        if names:
            self.show(*e.args, names)

    def show(self, x, y, names):
        self.bubble.clear()
        self.bubble.style(f'left: {x / 10}%; top: {y / 10.69}%; transform: translate({0 if x < 333 else -50 if x < 667 else -100}%, {'24px' if y < 535 else 'calc(-100% - 24px)'})')
        with self.bubble:
            if len(names) == 1:
                self.on_click(names[0])
                return
            ui.label('Choose a stop').classes('text-base font-bold')
            for name in names:
                ui.button(name, on_click=lambda _, name=name: self.show(x, y, [name])).props('outline dense no-caps').classes('solo-field-action w-full')

    def update(self, start=None, destination=None, pickup=None, shuttle=None):
        self.bubble.set_visibility(False)
        click = 'onclick="emitEvent(\'stop\', [])"' if self.on_click else ''
        svg = '<svg aria-label="Campus map" viewBox="0 0 1000 1069" style="width:100%;height:auto;display:block">'
        svg += f'<image alt="Legend indicating map features" aria-label="Legend" href="/static/maps/campus_map.svg" width="1000" height="1069" {click}/>'

        a, b, c = ON_ROAD.get(start) if start else None, \
                  ON_ROAD.get(pickup) if pickup else None, \
                  ON_ROAD.get(destination) if destination else None
        if a and b and a != b:
            svg += self.line(self.route(a, b), dashed=True)
        x = b or a
        if x and c:
            svg += self.line(self.route(x, c))

        for p, names in ICONS.items():
            svg += self.stop(*p, 2.2 if {start, pickup, destination} & set(names) else 1.4, self.on_click)
        if c:
            svg += self.pin(*c, RED)
        if a:
            svg += self.pin(*a, BLUE)
        if shuttle and x:
            p = x
            for _ in range(3):
                p = GRAPH[p][0]
            svg += self.shuttle(*p)

        self.map.set_content(svg + '</svg>')

    def route(self, source : tuple[float, float], target : tuple[float, float]):
        previous, queue = {}, [(0, source, None)]
        while queue:
            d, p, before = heapq.heappop(queue)
            if p in previous:
                continue
            previous[p] = before
            if p == target:
                break
            for q in GRAPH[p]:
                if q not in previous:
                    heapq.heappush(queue, (d + math.dist(p, q), q, p))
        path = []
        while p:
            path.append(p)
            p = previous[p]
        return path

    def line(self, points, dashed=False):
        dash = 'stroke-dasharray="14 12"' if dashed else ''
        path = ' '.join(f'{x:.0f},{y:.0f}' for x, y in points)
        return (f'<polyline points="{path}" fill="none" stroke="{BLUE}" stroke-width="10" '
                f'stroke-linecap="round" stroke-linejoin="round" {dash}/>')

    def pin(self, x, y, color, s=1.0):
        return (f'<g transform="translate({x},{y})"><g class="map-icon" transform="scale({s})" style="pointer-events:none">'
                f'<path d="M0 0 C-8 -14 -20 -26 -20 -40 A20 20 0 1 1 20 -40 C20 -26 8 -14 0 0Z" '
                f'fill="{color}" stroke="white" stroke-width="4"/>'
                f'<circle cy="-40" r="8" fill="white"/></g></g>')

    def stop(self, x, y, s=1.0, clickable=False):
        click = f'onclick="emitEvent(\'stop\', [{x}, {y}])" style="cursor:pointer"' if clickable else ''
        return (f'<g transform="translate({x},{y})"><g class="map-icon" transform="scale({s})" {click}>'
                f'<circle r="13" fill="white" stroke="{BLUE}" stroke-width="3"/>'
                f'<rect x="-7" y="-7" width="14" height="12" rx="3" fill="{BLUE}"/>'
                f'<rect x="-5" y="-5" width="10" height="4" fill="white"/>'
                f'<circle cx="-4" cy="7" r="2" fill="{BLUE}"/><circle cx="4" cy="7" r="2" fill="{BLUE}"/></g></g>')

    def shuttle(self, x, y, s=1.0):
        return (f'<g transform="translate({x},{y})"><g class="map-icon" transform="scale({s})">'
                f'<rect x="-36" y="-20" width="72" height="36" rx="8" fill="white" stroke="#1e3a8a" stroke-width="3"/>'
                f'<rect x="-30" y="-14" width="44" height="12" rx="2" fill="#60a5fa"/>'
                f'<rect x="18" y="-14" width="12" height="20" rx="2" fill="#60a5fa"/>'
                f'<rect x="-36" y="4" width="72" height="5" fill="{BLUE}"/>'
                f'<circle cx="-20" cy="17" r="7" fill="#333"/><circle cx="20" cy="17" r="7" fill="#333"/></g></g>')

    def legend(self, hint=False):
        rows = [
            (self.pin(30, 52, BLUE, 0.6), 'Your location'),
            (self.pin(30, 92, RED, 0.6), 'Destination'),
            (self.stop(30, 108), 'Shuttle stop'),
            (self.shuttle(30, 146, 0.5), 'Shuttle'),
        ]
        h = 215 if hint else 175
        svg = f'<svg viewBox="0 0 290 {h}"><rect width="290" height="{h}" rx="10" fill="white" stroke="#ccc" stroke-width="2"/>'
        if hint:
            svg += '<text x="20" y="196" font-family="Arial" font-size="20" font-style="italic" fill="#444">Click a stop to select it</text>'
        for i, (icon, text) in enumerate(rows):
            svg += icon + (f'<text x="70" y="{36 + i * 40}" font-family="Arial" '
                           f'font-size="24" fill="#111">{text}</text>')
        return svg + '</svg>'
