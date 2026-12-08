"""Per-visitor trip state, stored in NiceGUI's app.storage.user.

app.storage.user is tied to one browser session (a signed cookie), so each
visitor runs the demo independently and the reservation survives navigation
and page refresh. Logging out clears it.

Keys used:
  'trip_form'    - values entered on Plan Trip (kept when returning to edit)
  'reservation'  - the active reservation, or None
  'trip_notice'  - last ended trip ({'kind': 'cancelled' | 'completed', 'text': ...})
  'help_request' - last simulated assistance request result
"""

from datetime import date, datetime

from nicegui import app

from data import mock_data


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------
def to_minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(':')[:2]
    return int(hours) * 60 + int(minutes)


def from_minutes(total: int) -> str:
    total %= 24 * 60
    return f'{total // 60:02d}:{total % 60:02d}'


def add_minutes(hhmm: str, minutes: int) -> str:
    return from_minutes(to_minutes(hhmm) + minutes)


def format_time(hhmm: str) -> str:
    """'21:05' -> '9:05 PM' (works on Windows, unlike %-I)."""
    total = to_minutes(hhmm)
    hours, minutes = divmod(total, 60)
    suffix = 'AM' if hours < 12 else 'PM'
    return f'{hours % 12 or 12}:{minutes:02d} {suffix}'


def arrive_by_options(trip_date: str | None, now: datetime | None = None) -> dict:
    """Arrive By choices {'HH:MM': '9:30 AM'} in 30-minute steps.

    Future dates get the whole service day. Today starts at the first step that is
    at least ARRIVE_BY_MIN_NOTICE_MINUTES from now, so the list moves up as the day goes on.
    """
    step = mock_data.ARRIVE_BY_STEP_MINUTES
    start, end = to_minutes(mock_data.SERVICE_START), to_minutes(mock_data.SERVICE_END)
    now = now or datetime.now()
    try:
        day = date.fromisoformat(trip_date) if trip_date else now.date()
    except ValueError:
        day = now.date()
    if day < now.date():
        return {}
    if day == now.date():
        earliest = now.hour * 60 + now.minute + mock_data.ARRIVE_BY_MIN_NOTICE_MINUTES
        start = max(start, -(-earliest // step) * step)  # round up to the next step
    return {from_minutes(m): format_time(from_minutes(m)) for m in range(start, end + 1, step)}


def format_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f'{d.strftime("%a, %b")} {d.day}, {d.year}'


# ---------------------------------------------------------------------------
# Storage access
# ---------------------------------------------------------------------------
def get_form() -> dict:
    if 'trip_form' not in app.storage.user:
        app.storage.user['trip_form'] = {
            'date': date.today().isoformat(),
            'arrive_by': '',
            'pickup': None,
            'destination': None,
            'needs': [],  # the rider adds their own needs; nothing is assumed
        }
    return app.storage.user['trip_form']


def get_reservation() -> dict | None:
    return app.storage.user.get('reservation')


def save_reservation(reservation: dict) -> None:
    # Assigning the whole dict makes NiceGUI persist it immediately.
    app.storage.user['reservation'] = reservation


def update_reservation(**changes) -> dict:
    reservation = dict(get_reservation() or {})
    reservation.update(changes)
    save_reservation(reservation)
    return reservation


def end_trip(kind: str, text: str) -> None:
    app.storage.user['reservation'] = None
    app.storage.user['trip_notice'] = {'kind': kind, 'text': text}


def get_notice() -> dict | None:
    return app.storage.user.get('trip_notice')


def is_guest() -> bool:
    return bool(app.storage.user.get('is_guest'))


# ---------------------------------------------------------------------------
# Ride search (fictional)
# ---------------------------------------------------------------------------
def ride_incompatibilities(ride: dict, needs: list[str]) -> list[str]:
    """Return human-readable reasons this ride can't serve the selected needs."""
    problems = []
    if 'Wheelchair' in needs and ride['wheelchair_spaces_open'] < 1:
        problems.append('No wheelchair space available on this shuttle')
    for need in needs:
        if need != 'Wheelchair' and need not in ride['supports']:
            problems.append(f'Cannot accommodate: {need}')
    return problems


def search_rides(form: dict) -> dict:
    """Build ride options for the form values using the fixtures."""
    entry = mock_data.RIDES_BY_DESTINATION.get(form['destination'])
    if entry is None:
        return {'result': 'none', 'reason': 'No shuttle serves this stop in the demo data.', 'options': []}

    late_by = entry.get('late_by_minutes', 0)
    options = []
    for ride in entry['rides']:
        if late_by:  # alternative: arrives exactly late_by minutes after the requested time
            arrival = add_minutes(form['arrive_by'], late_by)
        else:        # arrives (lead - ride) minutes before the requested time
            arrival = add_minutes(form['arrive_by'], -(ride['lead_minutes'] - ride['ride_minutes']))
        pickup = add_minutes(arrival, -ride['ride_minutes'])
        options.append({
            **{k: v for k, v in ride.items() if k != 'supports'},
            'pickup_stop': form['pickup'],
            'bay': mock_data.STOPS[form['pickup']]['bay'],
            'destination': form['destination'],
            'pickup_time': pickup,
            'arrival_time': arrival,
            'problems': ride_incompatibilities(ride, form['needs']),
        })
    return {'result': entry['result'], 'reason': entry.get('reason', ''), 'late_by': late_by, 'options': options}


def build_reservation(option: dict, form: dict) -> dict:
    count = app.storage.user.get('booking_count', 0) + 1
    app.storage.user['booking_count'] = count
    return {
        'confirmation': f'SOLO-{1040 + count}',
        'shuttle_id': option['shuttle_id'],
        'route': option['route'],
        'pickup_stop': option['pickup_stop'],
        'bay': option['bay'],
        'destination': option['destination'],
        'date': form['date'],
        'arrive_by': form['arrive_by'],
        'pickup_time': option['pickup_time'],
        'original_pickup_time': option['pickup_time'],
        'arrival_time': option['arrival_time'],
        'ride_minutes': option['ride_minutes'],
        'needs': list(form['needs']),
        'status': 'scheduled',  # scheduled | delayed | waiting | arrived | boarded
        'eta_minutes': mock_data.DEFAULT_ETA_MINUTES,
        'scenario': 'on_time',
        'switched_from': None,
        'delay': None,
        'booked_at': datetime.now().strftime('%H:%M'),
    }


def pickup_directions(reservation: dict) -> str:
    stop = mock_data.STOPS[reservation['pickup_stop']]
    return stop['directions'].format(bay=reservation['bay'])


def wheelchair_space_text(reservation: dict) -> str:
    if 'Wheelchair' in reservation['needs']:
        return 'Wheelchair space reserved for you'
    return 'Not requested (wheelchair space available if needed)'


def boarding_hold_minutes(reservation: dict) -> int:
    extra = 10 if 'Extra boarding time' in reservation['needs'] else 0
    return mock_data.BOARDING['hold_minutes'] + extra


def validate_form(form: dict) -> dict:
    """Return {field: error message} for invalid inputs (empty means valid)."""
    errors = {}
    if not form.get('date'):
        errors['date'] = 'Enter a trip date.'
    else:
        try:
            if date.fromisoformat(form['date']) < date.today():
                errors['date'] = 'Trip date cannot be in the past.'
        except ValueError:
            errors['date'] = 'Enter a valid date (YYYY-MM-DD).'
    if not form.get('arrive_by'):
        errors['arrive_by'] = 'Choose the time you need to arrive by.'
    elif 'date' not in errors and form['arrive_by'] not in arrive_by_options(form.get('date')):
        errors['arrive_by'] = 'That time is no longer available. Choose a later time.'
    if not form.get('pickup'):
        errors['pickup'] = 'Choose your pickup location.'
    elif form['pickup'] not in mock_data.STOPS:
        errors['pickup'] = 'Choose a stop from the list.'
    if not form.get('destination'):
        errors['destination'] = 'Choose a destination.'
    elif form['destination'] not in mock_data.STOPS:
        errors['destination'] = 'Choose a stop from the list.'
    if form.get('pickup') and form.get('pickup') == form.get('destination'):
        errors['destination'] = 'Destination must be different from your pickup location.'
    return errors
