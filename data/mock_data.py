"""Fictional demo data for SoloTranspo.

Everything in this file is made up for the CECS 448 demo. There is no live
shuttle feed, map, GPS, or support system behind it. Edit the values here to
change stops, rides, delays, and support responses shown in the app.
"""

# ---------------------------------------------------------------------------
# Stops
# ---------------------------------------------------------------------------
# Each stop has a boarding bay, map coordinates on the CSULB campus, and
# plain-text accessible directions to it. Coordinates come from OpenStreetMap
# where a matching building or stop exists. The Hillside stops are prototype
# names placed in the campus residence area on Beach Drive (west campus).
# "{bay}" in the directions is replaced with the bay of the reserved shuttle.
STOPS = {
    'Library': {
        'bay': 'Bay A',
        'lat': 33.778001, 'lng': -118.115234,  # Real stop: "West Campus & Library" (OpenStreetMap)
        'directions': (
            'Leave the Library through the accessible north entrance (automatic doors). '
            'Follow the level concrete path 40 m east to the shuttle shelter. '
            '{bay} is marked with a blue wheelchair sign, and the curb is raised to ramp height.'
        ),
    },
    'Hillside Village': {
        'bay': 'Bay A',
        'lat': 33.781953, 'lng': -118.11997,  # Real stop: "Beach Drive & Dorms" (OpenStreetMap)
        'directions': (
            'From the Hillside Village lobby, take the ramp on the left side of the main steps '
            'down to Beach Drive. Turn right and continue 60 m on the sidewalk to {bay}, '
            'next to the bike racks.'
        ),
    },
    'Hillside Commons': {
        'bay': 'Bay A',
        'lat': 33.783358, 'lng': -118.118713,  # Approximate: by Los Alamitos Hall (residence area)
        'directions': (
            'Exit Hillside Commons through the east doors. Use the curb cut at the crosswalk, '
            'then follow the paved path 30 m to {bay} under the covered shelter.'
        ),
    },
    'Hillside Dining Hall': {
        'bay': 'Bay A',
        'lat': 33.783203, 'lng': -118.119492,  # Dining building in the residence area (OpenStreetMap)
        'directions': (
            'Leave the Dining Hall through the main entrance (power-assisted door). '
            'Follow the level walkway 25 m south to {bay}, beside the accessible seating area.'
        ),
    },
    'Engineering 3': {
        'bay': 'Bay A',
        'lat': 33.783666, 'lng': -118.111093,  # Engineering 3 building (OpenStreetMap)
        'directions': (
            'Take the elevator to the ground floor and exit through the west doors. '
            'Follow the covered walkway 30 m to {bay}. The walkway has no steps.'
        ),
    },
    'Student Union': {
        'bay': 'Bay A',
        'lat': 33.781278, 'lng': -118.113499,  # University Student Union (OpenStreetMap)
        'directions': (
            'Exit the Student Union through the accessible south entrance. '
            'Follow the ramp down to the plaza and continue 50 m to {bay}.'
        ),
    },
    'The Outpost Grill': {
        'bay': 'Bay A',
        'lat': 33.782353, 'lng': -118.110399,  # Outpost building (OpenStreetMap)
        'directions': (
            'From the Outpost Grill patio, use the curb cut at the crosswalk and follow the '
            'accessible path 50 m north to {bay} on Beach Drive.'
        ),
    },
}

# ---------------------------------------------------------------------------
# Campus map area
# ---------------------------------------------------------------------------
# CSULB campus outline from OpenStreetMap ((c) OpenStreetMap contributors, ODbL),
# simplified. The map dims everything outside it.
CAMPUS_OUTLINE = [[33.786878, -118.123129], [33.785735, -118.122574], [33.784733, -118.122297],
 [33.782193, -118.122168], [33.781492, -118.122206], [33.781472, -118.115411],
 [33.775516, -118.115442], [33.77543, -118.115135], [33.775427, -118.113106],
 [33.775309, -118.112321], [33.775059, -118.111406], [33.780565, -118.111402],
 [33.780563, -118.110105], [33.780794, -118.109937], [33.780426, -118.109201],
 [33.781627, -118.109182], [33.781657, -118.108196], [33.788134, -118.108163],
 [33.78814, -118.10981], [33.788553, -118.109803], [33.788627, -118.121041],
 [33.786152, -118.12108], [33.786878, -118.123129]]

# [[south, west], [north, east]]: the outline plus a small margin. The map cannot
# be panned or zoomed out beyond this box.
CAMPUS_BOUNDS = [[33.773859, -118.124629], [33.789827, -118.106663]]

# Stop chosen by the simulated "Use My Location" button.
SIMULATED_CURRENT_LOCATION = 'The Outpost Grill'

# Fictional shuttle service hours: the Arrive By choices run in 30-minute
# steps between these times (24-hour "HH:MM").
SERVICE_START = '06:00'
SERVICE_END = '23:30'
ARRIVE_BY_STEP_MINUTES = 30
# For a trip today, the first choice is at least this far from now, so the
# pickup (up to 25 minutes before arrival) is never already in the past.
ARRIVE_BY_MIN_NOTICE_MINUTES = 30

# ---------------------------------------------------------------------------
# Shuttles
# ---------------------------------------------------------------------------
# lead_minutes: how many minutes before the requested arrival time the shuttle
#               picks up (so pickup = arrive_by - lead_minutes).
# ride_minutes: travel time from pickup to destination.
# wheelchair_spaces_open: 0 means the wheelchair space is already taken.
# supports: accessibility needs this shuttle can accommodate.
ALL_NEEDS = {'Wheelchair', 'Mobility aid', 'Extra boarding time', 'Service animal', 'Other'}

_CAMPUS_LOOP = {
    'shuttle_id': 'STO-12',
    'route': 'Route A - Campus Loop',
    'lead_minutes': 25,
    'ride_minutes': 15,
    'wheelchair_spaces_open': 1,
    'supports': ALL_NEEDS,
}

_EXPRESS_FULL = {
    'shuttle_id': 'STO-07',
    'route': 'Route B - Express',
    'lead_minutes': 15,
    'ride_minutes': 9,
    'wheelchair_spaces_open': 0,  # Wheelchair space taken: not reservable with "Wheelchair"
    'supports': {'Mobility aid', 'Service animal'},
}

_HILLSIDE_LINE = {
    'shuttle_id': 'STO-04',
    'route': 'Route C - Hillside Line',
    'lead_minutes': 20,
    'ride_minutes': 12,
    'wheelchair_spaces_open': 2,
    'supports': ALL_NEEDS,
}

# Destination -> result type and rides.
#   'available'   : rides arrive by the requested time
#   'alternative' : no ride arrives in time; rides arrive `late_by_minutes` later
#   'none'        : no accessible rides; `reason` explains why
RIDES_BY_DESTINATION = {
    'Library': {'result': 'available', 'rides': [_CAMPUS_LOOP, _EXPRESS_FULL]},
    'Hillside Village': {'result': 'available', 'rides': [_HILLSIDE_LINE, _EXPRESS_FULL]},
    'Hillside Commons': {'result': 'available', 'rides': [_HILLSIDE_LINE]},
    'Hillside Dining Hall': {'result': 'available', 'rides': [_HILLSIDE_LINE]},
    'The Outpost Grill': {'result': 'available', 'rides': [_CAMPUS_LOOP]},
    'Engineering 3': {
        'result': 'alternative',
        'late_by_minutes': 20,
        'reason': 'No accessible shuttle reaches Engineering 3 by your requested time.',
        'rides': [{
            'shuttle_id': 'STO-15',
            'route': 'Route D - Engineering Connector',
            'lead_minutes': 18,
            'ride_minutes': 14,
            'wheelchair_spaces_open': 1,
            'supports': ALL_NEEDS,
        }],
    },
    'Student Union': {
        'result': 'none',
        'reason': (
            'The Student Union stop is closed for construction, and no accessible '
            'shuttle can drop off nearby at that time.'
        ),
        'rides': [],
    },
}

# ---------------------------------------------------------------------------
# Disruption (My Trip -> Refresh Shuttle Status)
# ---------------------------------------------------------------------------
# Minutes until pickup shown while the shuttle is on its way (simulated ETA).
DEFAULT_ETA_MINUTES = 8

DELAY = {
    'reason': 'Unexpected obstruction on the route',
    'detail': 'A delivery truck is blocking the shuttle lane. The shuttle is rerouting.',
    'delay_minutes': 12,
}

# Accessible replacement offered by "Switch to Another Shuttle".
REPLACEMENT_SHUTTLE = {
    'shuttle_id': 'STO-21',
    'route': 'Route A - Campus Loop (replacement)',
    'bay': 'Bay B',
    'pickup_after_original_minutes': 5,
    'eta_minutes': 13,
    'wheelchair_spaces_open': 1,
}

# Boarding details shown when the shuttle arrives.
BOARDING = {
    'ramp': 'Ramp deployed and ready',
    'wheelchair_space': 'Wheelchair space 2 is clear and reserved for you',
    'securement': 'Securement straps checked and available',
    'hold_minutes': 5,  # shuttle waits this long; +10 with "Extra boarding time"
}

# Demo scenarios for the next status refresh (chosen on My Trip).
STATUS_SCENARIOS = {
    'on_time': 'Shuttle arrives on time',
    'delay': 'Shuttle is delayed (replacement available)',
    'delay_no_replacement': 'Shuttle is delayed (no replacement available)',
}

# ---------------------------------------------------------------------------
# Help / Request Assistance (simulated)
# ---------------------------------------------------------------------------
HELP_ISSUES = [
    'Shuttle is delayed or missed',
    'Shuttle is unavailable',
    'Cannot find or reach the pickup stop',
    'Ramp or boarding problem',
    'Other',
]

HELP_SUPPORT_TYPES = [
    'In-person help at my stop',
    'Alternative accessible transportation',
    'Call me back',
    'Other',
]

HELP_SCENARIOS = {
    'connects': 'Support connects',
    'fails': 'Connection fails',
}

HELP_AGENT = {'name': 'Jordan (fictional agent)', 'response_minutes': 8}

# Campus-approved fallback shown when the support connection fails.
HELP_FALLBACK = {
    'name': 'Campus Accessible Van Service (fictional)',
    'phone': '(555) 010-4480',
    'van_eta_minutes': 20,
}
