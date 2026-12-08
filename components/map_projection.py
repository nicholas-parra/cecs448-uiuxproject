"""Latitude/longitude -> pixel coordinates for the self-drawn CSULB map.

Shared by tools/build_map.py (which draws static/campus_map.svg) and
components/route_preview.py (which draws stops and routes on top), so both
layers always line up. The map covers mock_data.CAMPUS_BOUNDS.
"""

import math

from data.mock_data import CAMPUS_BOUNDS

(SOUTH, WEST), (NORTH, EAST) = CAMPUS_BOUNDS
WIDTH = 1000  # SVG units; the map scales to its container


def _merc_y(lat: float) -> float:
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


_SPAN_X = math.radians(EAST - WEST)
_SPAN_Y = _merc_y(NORTH) - _merc_y(SOUTH)
HEIGHT = round(WIDTH * _SPAN_Y / _SPAN_X)


def project(lat: float, lng: float) -> tuple[float, float]:
    """Web Mercator, scaled so the campus box fills WIDTH x HEIGHT."""
    x = math.radians(lng - WEST) / _SPAN_X * WIDTH
    y = (_merc_y(NORTH) - _merc_y(lat)) / _SPAN_Y * HEIGHT
    return round(x, 1), round(y, 1)


def meters_per_unit() -> float:
    """Ground distance of one SVG unit at the campus latitude (for scale-aware widths)."""
    lat = (SOUTH + NORTH) / 2
    return 6371000 * _SPAN_X * math.cos(math.radians(lat)) / WIDTH
