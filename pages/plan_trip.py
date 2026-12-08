from nicegui import app, ui
from styles import plan_trip_page_style
from components.header import create_header
from components.accessibility_needs_dialog import AccessibilityNeedsDialog
from components.route_preview import route_preview
from components.fields import SELECT_PROPS, DateField
from data import mock_data
import trip_state as ts


class PlanTripPage:
    STOPS = list(mock_data.STOPS)  # Stop names live in data/mock_data.py

    def __init__(self) -> None:
        self.form = ts.get_form()  # Saved in the visitor's session, so edits are kept
        self.search_result = None
        self.reserved = None  # Reservation made on this page view (shows "Ride reserved")

        create_header(self.__class__.__name__)
        self.create_content()

    def create_content(self):
        ui.add_css(plan_trip_page_style)

        # Hero: the one pastel emphasis on this view
        with ui.column().classes('hero w-full gap-1'):
            ui.label('Plan trip').classes('eyebrow')
            ui.label('Where are you headed?').classes('page-title')
            ui.label('Choose a pickup stop, a destination, and when you need to arrive. '
                     'Accessible rides that fit your needs are listed below.').classes('hero-copy')

        self.active_trip_banner()

        with ui.row().classes('w-full items-stretch gap-4 flex-col lg:flex-row no-wrap'):
            # Trip details form card
            with ui.card().classes('w-full lg:w-5/12 gap-4'):
                ui.label('Trip details').classes('card-title')

                # Trip date/Arrival Time
                with ui.row().classes('w-full gap-3 no-wrap'):
                    with ui.element('div').classes('flex-1'):
                        self.trip_date = DateField('Trip date', self.form, 'date', on_change=self.date_changed)

                    # 30-minute steps; for today the list starts shortly after the current time
                    self.arrival_time = ui.select(
                        options=ts.arrive_by_options(self.form.get('date')),
                        label='Arrive by',
                    ) \
                        .props(SELECT_PROPS) \
                        .classes('flex-1')
                    self.refresh_arrival_options()
                    self.arrival_time.bind_value(self.form, 'arrive_by')

                # Accessibility Needs
                with ui.column().classes('w-full gap-2'):
                    ui.label('Accessibility needs').classes('eyebrow')

                    self.accessibility_dialog = AccessibilityNeedsDialog(
                        on_done=self.update_accessibility_summary,
                        selected=self.form['needs'],
                    )

                    self.needs_chips = ui.element('div').classes('chip-row')
                    self.render_needs_chips()

                ui.element('div').classes('divider')

                # Pickup and destination: two dropdowns side by side (stacked on phones)
                ui.label('Route').classes('eyebrow')
                with ui.element('div').classes('w-full grid grid-cols-1 sm:grid-cols-2 gap-3'):
                    with ui.column().classes('gap-1'):
                        self.current_location = ui.select(
                            options=self.STOPS,
                            label='Pickup',
                            on_change=self.route_changed,
                        ) \
                        .bind_value(self.form, 'pickup') \
                        .props(SELECT_PROPS + ' clearable') \
                        .classes('w-full')
                        ui.button(
                            text='Use my location',
                            icon='sym_r_my_location',
                            on_click=self.use_my_location
                        ).props('flat dense no-caps').classes('self-start text-primary use-location')

                    self.destination = ui.select(
                        options=self.STOPS,
                        label='Destination',
                        on_change=self.route_changed,
                    ) \
                    .bind_value(self.form, 'destination') \
                    .props(SELECT_PROPS + ' clearable') \
                    .classes('w-full')

                # Validation summary (stays on the page, announced to screen readers)
                self.error_summary = ui.label('').classes('w-full small font-semibold text-negative') \
                    .props('role=alert')

                ui.button(
                    text='Confirm trip',
                    icon='sym_r_search',
                    on_click=self.search_rides,
                ).classes('w-full btn-lg')

            # Route preview
            with ui.card().classes('w-full lg:flex-1'):
                self.route_card = ui.column().classes('w-full')
                self.render_route_preview()

        self.results = ui.column().classes('w-full gap-4').props('aria-live=polite')

    # ------------------------------------------------------------------ helpers
    def active_trip_banner(self):
        reservation = ts.get_reservation()
        if not reservation:
            return
        with ui.row().classes('status-box status-box-info w-full items-center justify-between gap-3'):
            with ui.column().classes('gap-0 flex-1'):
                ui.label('You have an active trip').classes('status-title')
                ui.label(
                    f'Shuttle {reservation["shuttle_id"]} from {reservation["pickup_stop"]} to '
                    f'{reservation["destination"]} (pickup {ts.format_time(reservation["pickup_time"])}). '
                    'Booking a new ride will replace it.'
                )
            ui.button('View my trip', icon='sym_r_arrow_forward',
                      on_click=lambda: ui.navigate.to('/my-trip')).props('outline')

    def render_route_preview(self):
        if not hasattr(self, 'route_card'):  # on_change can fire while the page is still being built
            return
        self.route_card.clear()
        with self.route_card:
            route_preview(self.form.get('pickup'), self.form.get('destination'))

    def route_changed(self, _=None):
        self.render_route_preview()

    def refresh_arrival_options(self):
        """Rebuild the Arrive By list for the chosen date; drop a time that is no longer offered."""
        options = ts.arrive_by_options(self.form.get('date'))
        if self.form.get('arrive_by') not in options:
            self.form['arrive_by'] = None
        self.arrival_time.set_options(options, value=self.form.get('arrive_by'))
        if options:
            self.arrival_time.props(remove='disable hint').props('label="Arrive by"')
        else:
            self.arrival_time.props('disable hint="No more times today. Choose a later date."')

    def date_changed(self, _=None):
        if hasattr(self, 'arrival_time'):  # on_change can fire while the page is still being built
            self.refresh_arrival_options()

    def render_needs_chips(self):
        self.needs_chips.clear()

        with self.needs_chips:
            needs = self.form['needs']
            if not needs:
                ui.label('None selected').classes('small muted self-center pr-2')
            for need in needs:
                ui.chip(text=need,
                    icon='sym_r_accessible' if need == 'Wheelchair' else 'sym_r_check_circle',
                    removable=True,
                    on_value_change=lambda _, need=need:
                        self.accessibility_dialog.remove_need(need)
                ).props(f'aria-label="{need} (press Delete or use the x to remove)"').classes('chip-selected')

            ui.chip(text='Add accessibility need',
                icon='sym_r_add',
                on_click=self.accessibility_dialog.open
            )

    def update_accessibility_summary(self, selected_needs):
        order = [name for name, _ in AccessibilityNeedsDialog.NEED_OPTIONS]
        self.form['needs'] = sorted(selected_needs, key=order.index)
        self.render_needs_chips()

    def use_my_location(self):
        self.current_location.set_value(mock_data.SIMULATED_CURRENT_LOCATION)
        ui.notify(f'Simulated location: {mock_data.SIMULATED_CURRENT_LOCATION}')

    def show_errors(self, errors: dict):
        fields = {
            'date': self.trip_date,
            'arrive_by': self.arrival_time,
            'pickup': self.current_location,
            'destination': self.destination,
        }
        for key, element in fields.items():
            if key in errors:
                element.props(f'error error-message="{errors[key]}"')
            else:
                element.props(remove='error error-message')

        if errors:
            self.error_summary.set_text(
                'Please fix the following: ' + ' '.join(errors.values())
            )
        else:
            self.error_summary.set_text('')

    # ------------------------------------------------------------------ search
    def search_rides(self):
        errors = ts.validate_form(self.form)
        self.show_errors(errors)
        if errors:
            self.results.clear()
            return

        self.search_result = ts.search_rides(self.form)
        self.reserved = None
        self.render_results()

    def render_results(self):
        self.results.clear()
        result = self.search_result
        if result is None:
            return

        with self.results:
            summary = (
                f'{self.form["pickup"]} to {self.form["destination"]} · '
                f'{ts.format_date(self.form["date"])} · arrive by {ts.format_time(self.form["arrive_by"])} · '
                f'Accessibility needs: {", ".join(self.form["needs"]) or "none"}'
            )

            if result['result'] == 'none':
                ui.label('No rides available').classes('section-title')
                with ui.column().classes('status-box status-box-error w-full gap-2'):
                    ui.label('Status: No accessible rides available for this trip.').classes('status-title')
                    ui.label(result['reason'])
                    ui.label(summary).classes('small')
                    with ui.row().classes('gap-2'):
                        ui.button('Change trip details', on_click=self.edit_details)
                        ui.button('Get help', on_click=lambda: ui.navigate.to('/help')).props('outline')
                return

            with ui.row().classes('w-full items-end justify-between gap-2'):
                with ui.column().classes('gap-0'):
                    ui.label('Alternative shuttles' if result['result'] == 'alternative' else 'Available rides') \
                        .classes('section-title')
                    ui.label(summary).classes('small muted')
                ui.button('Update details', icon='sym_r_edit', on_click=self.edit_details).props('outline')

            if result['result'] == 'alternative':
                with ui.column().classes('status-box status-box-warning w-full gap-1'):
                    ui.label(f'Status: {result["reason"]}').classes('status-title')
                    ui.label(
                        f'The option below arrives about {result["late_by"]} minutes after your '
                        'requested time. You can reserve it or change your trip details.'
                    )

            with ui.element('div').classes('w-full grid gap-4 md:grid-cols-2'):
                for option in result['options']:
                    self.ride_card(option, alternative=result['result'] == 'alternative')

    def ride_card(self, option: dict, alternative: bool):
        with ui.card().classes('w-full gap-3'):
            with ui.row().classes('w-full items-start justify-between no-wrap gap-2'):
                with ui.column().classes('gap-0'):
                    ui.label('Shuttle').classes('eyebrow')
                    ui.label(option['shuttle_id']).classes('key-number mono')
                    ui.label(option['route']).classes('small muted')
                if option['problems']:
                    ui.label('Not reservable').classes('pill pill-danger')
                elif alternative:
                    ui.label('Later than requested').classes('pill pill-warning')
                else:
                    ui.label('Fits your needs').classes('pill pill-success')

            arrival = ts.format_time(option['arrival_time'])
            if alternative:
                arrival += ' (later than requested)'
            if option['wheelchair_spaces_open'] > 0:
                space = f'Available ({option["wheelchair_spaces_open"]} open)'
            else:
                space = 'Not available (space already taken)'
            with ui.element('div').classes('facts'):
                for label, value in (
                    ('Pickup stop', f'{option["pickup_stop"]} ({option["bay"]})'),
                    ('Scheduled pickup', ts.format_time(option['pickup_time'])),
                    (f'Arrives at {option["destination"]}', arrival),
                    ('Wheelchair space', space),
                ):
                    ui.label(label).classes('fact-label')
                    ui.label(value).classes('fact-value')

            if option['problems']:
                with ui.column().classes('status-box status-box-error w-full gap-0'):
                    ui.label('Not reservable for your selected accessibility needs:').classes('font-semibold')
                    for problem in option['problems']:
                        ui.label(f'- {problem}')
                ui.button('Select ride').props('disable').classes('w-full') \
                    .tooltip('Unavailable for your selected accessibility needs')
            else:
                ui.label('Compatible with your selected accessibility needs.').classes('small text-positive')
                ui.button('Select ride', on_click=lambda _, o=option: self.review_ride(o)).classes('w-full')

    def edit_details(self):
        self.results.clear()
        self.search_result = None
        self.trip_date.run_method('focus')

    # ------------------------------------------------------------- reserve
    def review_ride(self, option: dict):
        existing = ts.get_reservation()

        with ui.dialog() as dialog, ui.card().classes('w-full max-w-lg gap-3'):
            ui.label('Review your ride').classes('section-title')
            ui.label(f'Shuttle {option["shuttle_id"]} · {option["route"]}').classes('muted')
            with ui.element('div').classes('facts'):
                for label, value in (
                    ('Date', ts.format_date(self.form['date'])),
                    ('Pickup', f'{option["pickup_stop"]} ({option["bay"]}) at {ts.format_time(option["pickup_time"])}'),
                    ('Drop-off', f'{option["destination"]} at {ts.format_time(option["arrival_time"])}'),
                    ('Accessibility needs', ', '.join(self.form['needs']) or 'none'),
                ):
                    ui.label(label).classes('fact-label')
                    ui.label(value).classes('fact-value')
            if 'Wheelchair' in self.form['needs']:
                ui.label('A wheelchair space will be reserved for you.').classes('small body-text')
            if existing:
                ui.label(
                    f'This replaces your current reservation on shuttle {existing["shuttle_id"]}.'
                ).classes('status-box status-box-warning w-full')
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Go back', on_click=dialog.close).props('outline')
                ui.button('Confirm reservation', on_click=lambda: self.confirm_reservation(option, dialog))
        dialog.open()

    def confirm_reservation(self, option: dict, dialog):
        reservation = ts.build_reservation(option, self.form)
        ts.save_reservation(reservation)
        app.storage.user['trip_notice'] = None
        dialog.close()
        ui.notify('Ride reserved', type='positive')  # before clear(): the dialog lives inside self.results

        self.results.clear()
        with self.results:
            ui.label('Ride reserved').classes('section-title')
            with ui.column().classes('status-box status-box-success w-full gap-2'):
                ui.label(f'Status: Booked. Confirmation {reservation["confirmation"]}.').classes('status-title')
                ui.label(
                    f'Shuttle {reservation["shuttle_id"]} will pick you up at {reservation["pickup_stop"]} '
                    f'({reservation["bay"]}) at {ts.format_time(reservation["pickup_time"])} on '
                    f'{ts.format_date(reservation["date"])}.'
                )
                ui.label(ts.wheelchair_space_text(reservation))
                ui.button('Go to my trip', icon='sym_r_arrow_forward',
                          on_click=lambda: ui.navigate.to('/my-trip')).classes('self-start')
