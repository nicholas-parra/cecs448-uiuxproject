import math
from datetime import datetime, timedelta

from nicegui import ui, app
from components.header import create_header
from components.trip_map import TripMap
from components.trip_status_dialogs import ShuttleArrivedDialog
from components.status_update_dialogs import StatusUpdateDialog, CancelTripDialog, AlternativeRidesDialog
from models.ride import Ride

from simulation.my_trip import (
    DEMO_SPEED, MIN_ETA_MINUTES, GRACE_MINUTES,
    STATUS_EVENT_MINUTES, DELAY_MINUTES, STATUS_EVENT_PICKUP, STATUS_EVENT_DESTINATION,
)
from mock.my_trip import ROUTE_NAME, BOARDING_INFO, RAMP_STATUS, SECUREMENT_INFO
from mock.shuttle_options import SHUTTLE_ROUTES

class MyTripPage:

    def __init__(self)-> None:
        create_header(self.__class__.__name__)
        self.reservation = app.storage.user.get('reservation', {})
        if self.reservation == {}: 
            def return_to_previous_page(): 
                return_dialog.close()
                ui.navigate.back()
            with ui.dialog().props('persistent') as return_dialog, ui.card():
                ui.label("The grace period ended, so your trip was canceled.")
                ui.button("Close", on_click=return_to_previous_page)
            return_dialog.open()

        # Remember when My Trip was first opened for this reservation, so leaving and returning doesn't restart the ETA
        self.reservation.setdefault('eta_start', datetime.now().isoformat())
        self.page_opened = datetime.fromisoformat(self.reservation['eta_start'])

        self.arrived_dialog = None # Set once the arrival dialog has been shown on this page
        self.status_dialog = None # Set once the status update (delay) dialog has been shown on this page
        self.grace_timer = None # Set once the grace period starts running on this page
        self.grace_label = None # Set once the boarding screen is built
        self.create_content()


    def create_content(self):
        ui.add_css("""
        .q-stepper__content {
            display: none !important; 
        }
        .q-stepper__header  {
            max-width: 100%;
            padding: 0 !important;
            margin: 0 !important;
            display: contents !important;
        }
        """)
        res = self.reservation

        # The trip may have finished while the user was away from this page
        if res.get('en_route_start') and self.minutes_until_destination() == 0:
            res['completed'] = True

        with ui.row().classes('w-full items-stretch gap-4 flex-col lg:flex-row'):

            with ui.card().classes('solo-panel w-full lg:w-5/12 bg-gray-300') as self.left_card:
                # This is where the ui for viewing ride information is going
                with ui.column().classes('w-full'):
                    # Steppers that show the user how far along they are in the process
                    # TO-DO
                    # Cannot get stepper to show numbers inside of stepper circle
                    with ui.row().classes('w-full justify-center'):
                        # We're going to have to move the stepper whenever we hit the next step (self.stepper.set_value('<step name>'))
                        with ui.stepper().props('flat').classes('flex-row flex-wrap !bg-transparent') as self.stepper:
                            ui.step('Pickup').props('active-icon=" " active-color="green"').classes('flex-1')
                            ui.step('Boarding').props('active-icon=" " active-color="green"').classes('flex-1')
                            ui.step('En Route').props('active-icon=" " active-color="green"').classes('flex-1')
                            ui.step('Complete').props('active-icon=" " active-color="green"').classes('flex-1')
                    
                    # Everything below the stepper changes with the step the user is on
                    self.content = ui.column().classes('w-full')
                    with self.content:
                        if res.get('completed'):
                            # Trip already finished, go straight back to Complete
                            self.stepper.set_value('Complete')
                            self.build_complete()
                        elif res.get('en_route_start'):
                            # User already boarded, go straight back to En Route
                            self.stepper.set_value('En Route')
                            self.build_pickup(en_route=True)
                        elif res.get('boarding_started'):
                            # User already pressed OK on the arrival dialog, go straight back to Boarding
                            self.stepper.set_value('Boarding')
                            self.build_boarding()
                            if not res.get('on_board'):
                                self.start_grace_timer() # Still waiting for the user to board
                        else:
                            self.build_pickup()

                    # Automatic status update countdown, I cannot see how this has a benefit
                    # If there is a status alert then the user should not have to manually checkt see
                    # with ui.card().classes('w-full bg-white rounded-lg items-center gap-1').props('flat'):
                    #     ui.label('Awaiting Automatic Status Update...').classes('font-bold')
                    #     ui.label('[XX seconds remaining]').classes('text-sm text-gray-600')

            TripMap(
                app.storage.user.get('trip_details', {}).get('current_location'),
                res.get('destination'),
                res.get('pickup_stop'),
                res.get('shuttle'),
            )

    def pickup_datetime(self) -> datetime:
        # When the shuttle reaches the pickup stop, as a datetime
        res = self.reservation
        return datetime.strptime(
            f"{res['trip_date']} {res['pickup_time']}",
            "%Y-%m-%d %I:%M %p"
        )

    def eta_elapsed(self) -> timedelta:
        # Simulated time the ETA has been running, it stops counting while the ETA is paused
        res = self.reservation
        end = datetime.fromisoformat(res['eta_paused_since']) if res.get('eta_paused_since') else datetime.now()
        real_elapsed = end - self.page_opened - timedelta(seconds=res.get('eta_paused_total', 0))
        return real_elapsed * DEMO_SPEED # Real time multiplied by DEMO_SPEED

    def minutes_until_pickup(self) -> int:
        # Minutes between the simulated time and the shuttle reaching the pickup stop (never below 0)
        simulated_now = self.page_opened + self.eta_elapsed()

        # The real pickup time may already be close or past, so never start below MIN_ETA_MINUTES
        # (plus the minutes added by a delay, which also moved the reservation's pickup time)
        delay = timedelta(minutes=self.reservation.get('eta_extra_minutes', 0))
        pickup = max(self.pickup_datetime(), self.page_opened + timedelta(minutes=MIN_ETA_MINUTES) + delay)
        return max(0, math.ceil((pickup - simulated_now).total_seconds() / 60))

    def minutes_until_destination(self) -> int:
        # Minutes left on the trip, counting down from MIN_ETA_MINUTES since the user boarded (never below 0)
        en_route_start = datetime.fromisoformat(self.reservation['en_route_start'])
        elapsed = (datetime.now() - en_route_start) * DEMO_SPEED
        return max(0, math.ceil((timedelta(minutes=MIN_ETA_MINUTES) - elapsed).total_seconds() / 60))

    def update_eta(self) -> None:
        # Called by the timer to refresh the ETA text
        if self.reservation.get('en_route_start'):
            # On the way to the destination, the trip is complete once the ETA runs out
            minutes = self.minutes_until_destination()
            self.eta_label.set_text(f"ETA: {minutes} min")
            if minutes == 0 and self.eta_timer is not None:
                self.show_complete()
            return

        minutes = self.minutes_until_pickup()
        self.eta_label.set_text(f"ETA: {minutes} min")

        # Delay case, interrupts the trip (and pauses the ETA) until the user chooses what to do
        if self.status_event_due() and self.status_dialog is None:
            self.show_status_update()
            return

        # Shuttle has arrived, show the dialog once per visit (until the user presses OK and boarding starts)
        if minutes == 0 and self.arrived_dialog is None:
            self.show_arrived()

    def status_event_due(self) -> bool:
        # The delay only happens on one trip, once, a few simulated minutes into the ETA
        res = self.reservation
        return (
            res['pickup_stop'] == STATUS_EVENT_PICKUP
            and res['destination'] == STATUS_EVENT_DESTINATION
            and not res.get('status_event_done')
            and self.eta_elapsed() >= timedelta(minutes=STATUS_EVENT_MINUTES)
        )

    def alternative_routes(self) -> list[dict]:
        # Other shuttles on the same trip that support the user's needs, empty if there are none
        res = self.reservation
        return [
            route for route in SHUTTLE_ROUTES
            if route['title'] != res['shuttle']
            and route['pickup_spot'] == res['pickup_stop']
            and route['destination'] == res['destination']
            and all(need in route['accessibility'] for need in res.get('needs', []))
        ]

    def show_status_update(self) -> None:
        res = self.reservation

        # Pause the ETA, this is saved so it stays paused if the user leaves (for example to the Help page)
        res.setdefault('eta_paused_since', datetime.now().isoformat())

        new_eta = self.pickup_datetime() + timedelta(minutes=DELAY_MINUTES)

        alternatives = self.alternative_routes()
        alternative_lines = None
        if alternatives:
            alternative = alternatives[0]
            alternative_lines = [
                f"{alternative['title']} · {ROUTE_NAME}",
                f"Arrives in {MIN_ETA_MINUTES} min", # The ETA restarts from the minimum after switching
            ]
            if 'Wheelchair' in res.get('needs', []):
                alternative_lines.append('Wheelchair space available')

        # Created inside left_card, since the content it was triggered from is replaced when the user picks an option
        with self.left_card:
            self.status_dialog = StatusUpdateDialog(
                new_eta=new_eta.strftime('%I:%M %p'),
                alternative=alternative_lines,
                on_keep_waiting=self.keep_waiting,
                on_switch=self.switch_shuttle,
                on_assistance=self.request_assistance,
                on_cancel=self.cancel_trip,
            )
        self.status_dialog.open()

    def keep_waiting(self) -> None:
        res = self.reservation

        # Resume the ETA, without counting the time it was paused
        if res.get('eta_paused_since'):
            paused = datetime.now() - datetime.fromisoformat(res['eta_paused_since'])
            res['eta_paused_total'] = res.get('eta_paused_total', 0) + paused.total_seconds()
            res.pop('eta_paused_since')

        # The delay never happens again for this reservation, and the shuttle is now later
        res['status_event_done'] = True
        res['eta_extra_minutes'] = res.get('eta_extra_minutes', 0) + DELAY_MINUTES
        self.delay_reservation_times(DELAY_MINUTES)

        self.rebuild_pickup()

    def rebuild_pickup(self) -> None:
        # Rebuild the Pickup screen so new shuttle details and times show
        if self.eta_timer is not None:
            self.eta_timer.cancel()
        self.content.clear()
        with self.content:
            self.build_pickup()

    def delay_reservation_times(self, minutes: int) -> None:
        # Move the pickup and arrival times later, keeping the formats they are stored in
        res = self.reservation
        arrival = datetime.strptime(f"{res['trip_date']} {res['arrival_time']}", "%Y-%m-%d %I:%M %p")
        pickup = self.pickup_datetime()
        res['pickup_time'] = (pickup + timedelta(minutes=minutes)).strftime('%I:%M %p')
        res['arrival_time'] = (arrival + timedelta(minutes=minutes)).strftime('%I:%M %p').lstrip('0')

    def request_assistance(self) -> None:
        # The ETA stays paused, so the user has to resolve this when they come back
        ui.navigate.to('/help')

    def ride_for(self, route: dict) -> Ride:
        # The new shuttle replaces the current one, so swap the current shuttle's wait time for the new shuttle's
        current = next((r for r in SHUTTLE_ROUTES if r['title'] == self.reservation['shuttle']), route)
        pickup = self.pickup_datetime() - timedelta(minutes=current['wait_time']) + timedelta(minutes=route['wait_time'])
        return Ride(
            title=route['title'],
            pickup_time=pickup.strftime('%I:%M %p'),
            trip_time=f"{route['trip_time']} minutes",
            pickup_spot=route['pickup_spot'],
            accommodations=', '.join(route['accessibility']),
        )

    def ride_arrival(self, ride: Ride) -> datetime:
        # When the ride reaches the destination (pickup time plus the length of the trip)
        pickup = datetime.strptime(f"{self.reservation['trip_date']} {ride.pickup_time}", "%Y-%m-%d %I:%M %p")
        return pickup + timedelta(minutes=int(ride.trip_time.split()[0]))

    def switch_shuttle(self) -> None:
        res = self.reservation

        options = []
        for route in self.alternative_routes():
            ride = self.ride_for(route)
            arrival = self.ride_arrival(ride).strftime('%I:%M %p').lstrip('0')
            options.append({
                'ride': ride,
                'lines': [
                    f"{ride.title} · {ROUTE_NAME}",
                    f"{ride.pickup_time} → {arrival}",
                    ride.pickup_spot,
                    ride.accommodations,
                ],
            })

        needs = ', '.join(res.get('needs', [])) or 'No needs'

        # Created inside left_card, since it is opened from a dialog that lives there
        with self.left_card:
            self.alternatives_dialog = AlternativeRidesDialog(
                summary=f"{res['pickup_stop']} → {res['destination']} · {needs}",
                options=options,
                on_select=self.select_alternative,
                on_back=self.status_dialog.open,
            )
        self.alternatives_dialog.open()

    def select_alternative(self, ride: Ride) -> None:
        res = self.reservation

        # The trip details now match the new shuttle (the pickup stop stays the same)
        res['shuttle'] = ride.title
        res['pickup_time'] = ride.pickup_time
        res['arrival_time'] = self.ride_arrival(ride).strftime('%I:%M %p').lstrip('0')
        res['accommodations'] = ride.accommodations

        # The delay is resolved, so restart the ETA (back to MIN_ETA_MINUTES) and never interrupt again
        res['status_event_done'] = True
        res['eta_start'] = datetime.now().isoformat()
        self.page_opened = datetime.fromisoformat(res['eta_start'])
        for key in ('eta_paused_since', 'eta_paused_total', 'eta_extra_minutes'):
            res.pop(key, None)

        self.rebuild_pickup()
        ui.notify(f'Switched to {ride.title}.')

    def cancel_trip(self) -> None:
        # Ask the user to confirm, and let them go back to the other options if they change their mind
        # Created inside left_card, since it is opened from a dialog that lives there
        with self.left_card:
            self.cancel_dialog = CancelTripDialog(
                on_yes=self.reset_reservation, # Clears the trip and goes back to Plan Trip
                on_no=self.status_dialog.open,
            )
        self.cancel_dialog.open()

    def _total_grace_minutes(self):
        total = GRACE_MINUTES
        print(self.reservation)
        if "Extra boarding time" in self.reservation['needs']: total += 10
        return total

    def show_arrived(self) -> None:
        res = self.reservation
        available_until = self.pickup_datetime() + timedelta(minutes=self._total_grace_minutes())

        # Created inside left_card, since the ETA row it was triggered from is removed when boarding starts
        with self.left_card:
            self.arrived_dialog = ShuttleArrivedDialog(
                reservation=res,
                route=ROUTE_NAME,
                arrived_at=res['pickup_time'],
                available_until=available_until.strftime('%I:%M %p'),
                boarding=BOARDING_INFO,
                on_ok=self.show_boarding, # Boarding screen shows after OK
            )
        self.arrived_dialog.open()

        # The grace period runs in real time, starting when the shuttle first arrives
        self.start_grace_timer()

    def grace_start_time(self) -> datetime:
        # Old reservations may not have a start time yet, so the grace period starts now for them
        self.reservation.setdefault('grace_start', datetime.now().isoformat())
        return datetime.fromisoformat(self.reservation['grace_start'])

    def grace_time_left(self) -> timedelta:
        return timedelta(minutes=self._total_grace_minutes()) - (datetime.now() - self.grace_start_time())

    def start_grace_timer(self) -> None:
        self.grace_start_time() # Makes sure the start time is saved

        # Created inside left_card so it keeps running when the page content is swapped
        with self.left_card:
            self.grace_timer = ui.timer(1, self.check_grace_period)

    def update_grace_label(self) -> None:
        seconds = max(0, int(self.grace_time_left().total_seconds()))
        assert self.grace_label is not None
        self.grace_label.set_text(
            f"You have {seconds // 60}:{seconds % 60:02d} left to board before your trip is canceled."
        )

    def check_grace_period(self) -> None:
        def accept_cancellation():
            cancellation_dialog.close()
            self.reset_reservation()

        # Called every second, updates the countdown and ends the trip if the grace period is over
        if self.grace_label is not None:
            self.update_grace_label()

        if self.grace_time_left() <= timedelta(0):
            if self.grace_timer is not None:
                self.grace_timer.cancel()
            with ui.dialog().props('persistent') as cancellation_dialog, ui.card():
                ui.label("The grace period ended, so your trip was canceled.")
                ui.button("Close", on_click=accept_cancellation)
            cancellation_dialog.open()
            # ui.notify('The grace period ended, so your trip was canceled.', type='warning')
            # Short delay so the message can be read before the page changes
            # ui.timer(3, self.reset_reservation, once=True)

    def confirm_boarded(self) -> None:
        # User boarded in time, so the grace period no longer applies
        self.reservation['on_board'] = True
        if self.grace_timer is not None:
            self.grace_timer.cancel()

        self.show_en_route()

    def show_en_route(self) -> None:
        # Remember when the trip started, so leaving and returning doesn't restart the ETA
        self.reservation['en_route_start'] = datetime.now().isoformat()

        self.grace_label = None # It is removed along with the boarding screen
        self.stepper.set_value('En Route')

        self.content.clear()
        with self.content:
            self.build_pickup(en_route=True)

    def show_complete(self) -> None:
        # Remember that the trip finished, so leaving and returning stays on this screen
        self.reservation['completed'] = True

        assert self.eta_timer is not None
        self.eta_timer.cancel() # No ETA once the trip is complete
        self.stepper.set_value('Complete')

        self.content.clear()
        with self.content:
            self.build_complete()

    def show_boarding(self) -> None:
        # Remember that boarding started, so leaving and returning stays on this screen
        self.reservation['boarding_started'] = True

        assert self.eta_timer is not None
        self.eta_timer.cancel() # No ETA on the boarding screen
        self.stepper.set_value('Boarding')

        self.content.clear()
        with self.content:
            self.build_boarding()

    # Shared by the Pickup screen and the En Route screen, which only differ in a few labels
    def build_pickup(self, en_route: bool = False) -> None:
        res = self.reservation
        self.eta_timer = None # Created below, once the ETA row exists

        # Show status and ETA
        with ui.row().classes('w-full justify-between items-center'):
            status = 'En route to destination' if en_route else 'Shuttle on the way.'
            ui.label(status).classes('bg-gray-600 text-white text-sm px-3 py-1')

            # Minutes in large text, arrival time next to it in smaller text
            with ui.row().classes('items-baseline gap-2'):
                self.eta_label = ui.label().classes('text-2xl font-bold')
                ui.label(f"({res['arrival_time'] if en_route else res['pickup_time']})").classes('text-sm text-gray-600')

            self.update_eta() # Fill in the value right away

        # Created inside left_card, so it is not removed along with the content it updates
        with self.left_card:
            self.eta_timer = ui.timer(max(1, 30 / DEMO_SPEED), self.update_eta) # Then refresh (every second at DEMO_SPEED = 60)

        # Shows the users the Shuttle ID
        with ui.card().classes('w-full bg-transparent border-2 border-gray-600 rounded-lg').props('flat'):
            ui.label('Vehicle identifier:').classes('text-sm text-gray-600')
            ui.label(res['shuttle']).classes('text-3xl font-bold')

        # Ride details (route, pickup stop/time or destination/arrival time, and reserved accommodation)
        with ui.card().classes('w-full bg-white rounded-lg gap-1').props('flat'):
            # Pickup details before boarding, destination details once the user is on the shuttle
            where_and_when = [
                ('Destination', res['destination']),
                ('Arrival Time', res['arrival_time']),
            ] if en_route else [
                ('Pickup Stop', res['pickup_stop']),
                ('Pickup Time', res['pickup_time']),
            ]

            rows = [
                # Hardcode, not provided route name
                ('Route', ROUTE_NAME),
                *where_and_when,
            ]
            # Hardcoded never captured, but I would imagine that this would only be shown in the cases where user selects this as need.
            rows = rows + [('Wheelchair Space', '2')] if 'Wheelchair' in self.reservation['needs'] else rows
            for label, value in rows:
                with ui.row().classes('w-full justify-between'):
                    ui.label(label).classes('font-bold')
                    ui.label(value).classes('text-gray-600')

    def build_complete(self) -> None:
        res = self.reservation

        # Show status and shuttle ID
        with ui.row().classes('w-full justify-between items-center'):
            ui.label('Trip complete').classes('bg-gray-600 text-white text-sm px-3 py-1')
            ui.label(res['shuttle']).classes('text-xl font-bold')

        # Trip summary (where the user arrived and when)
        with ui.card().classes('w-full bg-white rounded-lg gap-1').props('flat'):
            with ui.row().classes('items-center gap-2'):
                ui.icon('check_circle', size='sm', color='green')
                ui.label(f"You've arrived at {res['destination']}").classes('text-lg font-bold')

            for label, value in [
                ('Route', ROUTE_NAME),
                ('Destination', res['destination']),
                ('Arrival Time', res['arrival_time']),
            ]:
                with ui.row().classes('w-full justify-between'):
                    ui.label(label).classes('font-bold')
                    ui.label(value).classes('text-gray-600')

        # Ends the trip, clears the reservation and goes back to Plan Trip
        ui.button('Done', on_click=self.reset_reservation) \
            .props('no-caps unelevated') \
            .classes('solo-primary w-full text-white')

    def build_boarding(self) -> None:
        res = self.reservation

        # Show status and shuttle ID
        with ui.row().classes('w-full justify-between items-center'):
            ui.label('Boarding').classes('bg-gray-600 text-white text-sm px-3 py-1')
            ui.label(res['shuttle']).classes('text-xl font-bold')

        # Boarding readiness (ramp, securement, and when the shuttle arrived)
        with ui.card().classes('w-full bg-white rounded-lg gap-1').props('flat'):
            ui.label('Boarding Readiness').classes('text-lg font-bold')
            rows = []
            if ("Wheelchair" in self.reservation['needs']):
                rows += [
                    ('Ramp', RAMP_STATUS),
                    ('Securement', SECUREMENT_INFO),
                ]
            rows += [
                ('Arrival Time', f"Arrived at {res['pickup_time']}"),
            ]
            for label, value in rows:
                with ui.row().classes('w-full justify-between'):
                    ui.label(label).classes('font-bold')
                    ui.label(value).classes('text-gray-600')

        # Countdown of the grace period, in red so it stands out
        self.grace_label = ui.label().classes('text-sm text-red-600 font-bold px-2')
        if res.get('on_board'):
            self.grace_label.set_visibility(False) # Already boarded, nothing to count down
        else:
            self.update_grace_label()

        with ui.row().classes('w-full gap-2 flex-nowrap'):
            # Help goes to the Help page instead of a Request Assistance flow
            ui.button('Ask for Help', color='black', on_click=lambda: ui.navigate.to('/help')) \
                .props('outline rounded no-caps') \
                .classes('!bg-white')

            ui.button("I'm On Board", on_click=self.confirm_boarded) \
                .props('no-caps unelevated') \
                .classes('solo-primary flex-1 text-white')


    # Status Update --> Cancel Trip --> Cancel Dialog --> Confirm Cancellation pressed
    def reset_reservation(self):
        app.storage.user['reservation'] = None
        app.storage.user['trip_details'] = None
        ui.navigate.to('/plan-trip')