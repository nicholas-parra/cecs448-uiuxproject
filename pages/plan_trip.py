from dataclasses import asdict
from nicegui import app, ui
from components.ride_reserved_dialog import RideReservedDialog
from styles import plan_trip_page_style
from components.header import create_header
from components.accessibility_needs_dialog import AccessibilityNeedsDialog
from components.confirm_trip_dialogs import ConfirmTripDialogs
from components.shuttle_options import get_shuttle_options
from components.trip_map import TripMap
from models.ride import Ride
from models.reservation import Reservation
from datetime import date, datetime
from mock.location_data import LOCATIONS, DESTINATIONS

class PlanTripPage:

    def __init__(self) -> None:
        if not app.storage.user.get('trip_details'):
            app.storage.user['trip_details'] = {
                'trip_date': date.today().isoformat(),
                'arrival_time': None,
                'current_location': None,
                'destination': None,
                'accessibility_needs': []
            }
        self.form = app.storage.user['trip_details']
        self.confirm_trip_dialog = None
        create_header(self.__class__.__name__)
        self.create_content()

    def create_content(self) -> None:
        ui.add_css(plan_trip_page_style)

        with ui.row().classes('w-full items-stretch gap-4 flex-col lg:flex-row'):
            # Trip details form card
            with ui.card().classes('solo-panel w-full lg:w-5/12 bg-gray-300 justify-between'):
                ui.label('Trip Details').classes('solo-section-title text-xl font-bold')

                # Trip date/Arrival Time
                with ui.row().classes('w-full'):
                    with ui.column().classes('flex-1 gap-1'):
                        ui.label('Trip Date').classes('text-sm font-bold')
                        self.trip_date = ui.input(placeholder='Enter trip date') \
                            .props(f'outlined dense type=date') \
                            .classes('w-full trip-field') \
                            .bind_value(self.form, "trip_date")

                    with ui.column().classes('flex-1 gap-1'):
                        ui.label('Arrive By').classes('text-sm font-bold')
                        self.arrival_time = ui.input(placeholder='Enter arrival time') \
                            .props(f'outlined dense type=time') \
                            .classes('w-full trip-field') \
                            .bind_value(self.form, "arrival_time")

                # Accessibility Needs
                with ui.column().classes('gap-1'):
                    self.accessibility_summary = ui.label(
                        'Accessibility Needs'
                    ).classes('text-sm font-bold')

                    self.accessibility_dialog = AccessibilityNeedsDialog(
                        on_done=self.update_accessibility_summary
                    )

                    with ui.row().classes('gap-0') as self.needs_chips:
                        ui.chip(text='Add Accessibility Need', 
                            icon="add",
                            on_click=self.accessibility_dialog.open
                        ).props('outline rounded').classes("!bg-white")

                    self.accessibility_dialog.selected = set(self.form['accessibility_needs'])
                    self.update_accessibility_summary(self.accessibility_dialog.selected)

                ui.label("(Use My Location simulates a location feature and always returns 'The Outpost Grill')").classes("solo-note")
                # Current Location
                with ui.column().classes('w-full gap-1'):
                    ui.label('Current Location').classes('text-sm font-bold')

                    with ui.row() \
                    .classes('solo-location-field w-full gap-2 pr-1 flex-nowrap trip-field items-center') \
                    .style('border: 1px solid var(--solo-border);'):
                        self.current_location = ui.select(
                            options=LOCATIONS,
                            label='Enter current location',
                            value=self.form.get('current_location', None),
                            with_input=True,
                            on_change=lambda loc:
                                self.change_current_location(loc.value)
                        ) \
                        .props(f'outlined dense hide-dropdown-icon use-chips') \
                        .classes('w-full trip-field')

                        ui.button(
                            text='Use My Location', 
                            color="black",
                            on_click=self.use_my_location
                        ) \
                        .props('outline rounded dense no-caps') \
                        .classes('solo-field-action rounded-full whitespace-nowrap !bg-white')

                        ui.button(
                            text='Clear', 
                            color="black",
                            on_click=lambda: self.current_location.set_value(None)
                        ) \
                        .props('outline rounded dense no-caps') \
                        .classes('solo-field-action rounded-full whitespace-nowrap !bg-white')

                # Destination
                with ui.card().classes('solo-subpanel w-full gap-3 bg-gray-400'):
                    # Field
                    with ui.column().classes('w-full gap-1'):
                        ui.label('Destination').classes('text-sm font-bold')

                        with ui.row() \
                        .classes('solo-location-field w-full gap-2 pr-1 flex-nowrap trip-field items-center') \
                        .style('border: 1px solid var(--solo-border);'):
                            self.destination = ui.select(
                                options=DESTINATIONS,
                                label='Search for destination',
                                value=self.form.get('destination', None),
                                with_input=True,
                                on_change=
                                    lambda place: 
                                        self.change_destination(place.value)
                            ) \
                            .props(f'outlined dense hide-dropdown-icon use-chips') \
                            .classes('w-full trip-field')

                            ui.button(
                                text='Clear', 
                                color="black",
                                on_click=lambda: self.destination.set_value(None)
                            ) \
                            .props('outline rounded dense no-caps') \
                            .classes('solo-field-action rounded-full whitespace-nowrap !bg-white')

                    with ui.column().classes('w-full gap-1'):
                        ui.label('Recent Destinations').classes('text-sm font-bold')

                        self.places_chips()

                with ui.row(align_items='center').classes('w-full justify-center'):
                    ui.button(
                        text='Find Rides',
                        on_click=self.search_rides,
                    ).classes('solo-primary solo-wide rounded-lg')

            # Map card
            self.trip_map = TripMap(self.form.get('current_location'), self.form.get('destination'), on_click=self.pick_stop)

        self.results = ui.column().classes('w-full gap-3')

    def update_accessibility_summary(self, selected_needs: set[str]) -> None:
        self.form['accessibility_needs'] = list(selected_needs)
        self.needs_chips.clear()

        def remove_need(need):
            self.accessibility_dialog.remove_need(need)
            self.form['accessibility_needs'].remove(need)

        with self.needs_chips:
            if selected_needs:
                for need in selected_needs:
                    ui.chip(text=need, 
                        icon='label', 
                        color='silver', 
                        removable=True, 
                        on_value_change=lambda _, need=need: 
                            remove_need(need)
                    )

            ui.chip(text='Add Accessibility Need', 
                icon="add",
                on_click=self.accessibility_dialog.open
            ).props('outline rounded').classes("!bg-white")

    def use_my_location(self) -> None:
        self.current_location.set_value("The Outpost Grill")
        ui.notify('Looking up your location…')

    @ui.refreshable_method
    def places_chips(self) -> None:
        recent_places = app.storage.user['recent_places']
        if len(recent_places) == 0:
            ui.label("No destinations have been recently selected.").classes("text-xs text-gray-600")

        with ui.row().classes('gap-0'):
            for stop in recent_places:
                ui.chip(
                    text=stop, 
                    color="white", 
                    on_click=lambda _, stop=stop: self.destination.set_value(stop)
                )

    def pick_stop(self, name: str) -> None:
        ui.label(name).classes('text-base font-bold')
        with ui.row().classes('gap-2 max-sm:flex-col'):
            if name in LOCATIONS:
                ui.button('Set current location', on_click=lambda: self.current_location.set_value(name)).props('outline dense no-caps').classes('solo-field-action px-2')
            if name in DESTINATIONS:
                ui.button('Set destination', on_click=lambda: self.destination.set_value(name)).props('outline dense no-caps').classes('solo-field-action px-2')

    def change_current_location(self, location: str | None) -> None:
        self.form['current_location'] = location
        self.trip_map.update(self.form.get('current_location'), self.form.get('destination'))

    def change_destination(self, location: str | None) -> None:
        # Update the stored destination even when cleared
        self.form['destination'] = location
        self.trip_map.update(self.form.get('current_location'), self.form.get('destination'))
        if location is None:
            return

        if location not in app.storage.user['recent_places']:
            app.storage.user['recent_places'].insert(0, location)
            if len(app.storage.user['recent_places']) > 3:
                app.storage.user['recent_places'].pop()

        self.places_chips.refresh()

    def validate_form(self) -> dict[str, str]:
        errors = {}
        if not self.form.get('trip_date'):
            errors['trip_date'] = "Trip date is missing."
        elif date.fromisoformat(self.form['trip_date']) < date.today():
            errors['trip_date'] = 'Trip date cannot be in the past.'

        if not self.form.get('arrival_time'):
            errors['arrival_time'] = "Arrival time is missing."
        elif self.form.get('trip_date'):
            # Combine the selected date and arrival time
            requested_arrival = datetime.fromisoformat(
                f"{self.form['trip_date']}T{self.form['arrival_time']}"
            )
            # Check if the requested arrival is in the past
            if requested_arrival < datetime.now():
                errors['arrival_time'] = 'Arrival time cannot be in the past.'
        
        if not self.form.get('current_location'):
            errors['current_location'] = "Starting location is missing."

        if not self.form.get('destination'):
            errors['destination'] = "Destination is missing."
        elif self.form.get('current_location', '') == self.form.get('destination'):
            errors['destination'] = "Destination must be different from starting location."

        return errors

    def error_message(self, msg: str) -> str:
        return f'error error-message="{msg}"'

    def show_errors(self, errors: dict[str, str]) -> None:
        if errors.get('trip_date'):
            error_msg = f'error error-message="{errors['trip_date']}"'
            self.trip_date.props(add=error_msg)
        if errors.get('arrival_time'):
            error_msg = f'error error-message="{errors['arrival_time']}"'
            self.arrival_time.props(add=error_msg)
        if errors.get('current_location'):
            error_msg = f'error error-message="{errors['current_location']}"'
            self.current_location.props(add=error_msg)
        if errors.get('destination'):
            error_msg = f'error error-message="{errors['destination']}"'
            self.destination.props(add=error_msg)

    def search_rides(self) -> None:
        # Clear memory from previous dialogs
        if self.confirm_trip_dialog is not None:
            self.confirm_trip_dialog.dialog.delete()
            self.confirm_trip_dialog = None

        errors = self.validate_form()
        if errors:
            self.show_errors(errors)
            ui.notify('There are errors with your form', type='negative')
            return

        calculated_state, calculated_shuttle_options = \
            get_shuttle_options(self.form)

        self.confirm_trip_dialog = ConfirmTripDialogs(
            current_location=self.form['current_location'] or "The Outpost Grill",
            destination=self.form['destination'] or "Library",
            needs=self.form['accessibility_needs'] or ["Wheelchair"],
            state=calculated_state,
            shuttle_options=calculated_shuttle_options,
            on_select_ride=self.select_ride,
        )

        self.confirm_trip_dialog.open()

    def select_ride(self, selected_ride: Ride) -> None:
        self.reservation = Reservation.from_ride(
            selected_ride,
            self.form
        )

        # Persist reservation across pages
        app.storage.user['reservation'] = asdict(
            self.reservation
        )

        self.ride_reserved_dialog = RideReservedDialog(
            reservation=self.reservation
        )

        self.ride_reserved_dialog.open()