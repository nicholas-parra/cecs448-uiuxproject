from nicegui import app, ui
from components.header import create_header
from components.route_preview import route_preview
from data import mock_data
import trip_state as ts

STATUS_TEXT = {
    'scheduled': 'Reserved - shuttle on the way',
    'delayed': 'Delayed - your input is needed',
    'waiting': 'Delayed - waiting for the same shuttle',
    'arrived': 'Arrived - boarding ready',
    'boarded': 'Boarding confirmed',
}

STAGES = ['Pickup', 'Boarding', 'En route', 'Complete']


class MyTripPage:
    def __init__(self) -> None:
        create_header(self.__class__.__name__)
        self.container = ui.column().classes('w-full gap-4')
        # Dialogs live outside the container so re-rendering never deletes an open dialog
        self.dialog_host = ui.element('div')
        self.render()

    # ------------------------------------------------------------------ layout
    def render(self):
        self.container.clear()
        reservation = ts.get_reservation()
        with self.container:
            if not reservation:
                self.render_no_trip()
            else:
                self.render_trip(reservation)

    def render_no_trip(self):
        notice = ts.get_notice()
        with ui.column().classes('hero w-full gap-1'):
            ui.label('My trip').classes('eyebrow')
            ui.label('No active trip').classes('page-title')
            ui.label('Plan a trip to see your shuttle, pickup stop, and boarding status here.') \
                .classes('hero-copy')

        if notice and notice.get('kind') == 'cancelled':
            with ui.column().classes('status-box status-box-warning w-full gap-1').props('role=status'):
                ui.label('Status: Trip cancelled').classes('status-title')
                ui.label(notice['text'])
                ui.label('You have no active reservation. No shuttle will wait for you.')
        elif notice and notice.get('kind') == 'completed':
            with ui.column().classes('status-box status-box-success w-full gap-1').props('role=status'):
                ui.label('Status: Trip demo finished').classes('status-title')
                ui.label(notice['text'])
        else:
            with ui.column().classes('status-box w-full gap-1').props('role=status'):
                ui.label('Status: No active trip').classes('status-title')
                ui.label('You have not reserved a shuttle yet.')

        with ui.row().classes('gap-2'):
            ui.button('Plan a trip', icon='sym_r_route', on_click=lambda: ui.navigate.to('/plan-trip'))
            ui.button('Get help', on_click=lambda: ui.navigate.to('/help')).props('outline')

    def render_trip(self, r: dict):
        status = r['status']
        tone = {'scheduled': 'info', 'delayed': 'warning', 'waiting': 'warning',
                'arrived': 'success', 'boarded': 'success'}[status]

        # Hero: shuttle ID, status, and trip stage (the one pastel emphasis on this view)
        with ui.column().classes('hero w-full gap-3'):
            with ui.row().classes('w-full items-start justify-between gap-4'):
                with ui.column().classes('gap-0'):
                    ui.label('My trip · your shuttle').classes('eyebrow')
                    ui.label(r['shuttle_id']).classes('page-title mono')
                    ui.label(f'{r["pickup_stop"]} ({r["bay"]}) to {r["destination"]}').classes('body-text')
                with ui.column().classes('items-end gap-1'):
                    ui.label('Pickup time').classes('eyebrow')
                    ui.label(ts.format_time(r['pickup_time'])).classes('key-number')

            # Stage indicator (text, not color only)
            stage_index = 1 if status in ('arrived', 'boarded') else 0
            with ui.element('div').classes('stage-track').props('role=list aria-label="Trip stage"'):
                for i, stage in enumerate(STAGES):
                    label = f'{i + 1}. {stage}'
                    classes = 'stage'
                    if i == stage_index:
                        label += ' (current)'
                        classes += ' stage-current'
                    elif i < stage_index:
                        classes += ' stage-done'
                    elif i > 1:
                        label += ' (not in this demo)'
                    ui.label(label).classes(classes).props('role=listitem')

        # Status banner
        with ui.column().classes(f'status-box status-box-{tone} w-full gap-1').props('role=status aria-live=polite'):
            ui.label(f'Status: {STATUS_TEXT[status]}').classes('status-title')
            if status == 'scheduled':
                note = f'ETA to pickup: about {r["eta_minutes"]} minutes (simulated).'
                if r.get('switched_from'):
                    note = f'Switched from shuttle {r["switched_from"]}. ' + note
                ui.label(note)
            elif status == 'delayed':
                d = r['delay']
                ui.label(f'Reason: {d["reason"]}. {d["detail"]}')
                ui.label(f'Revised pickup: {ts.format_time(d["revised_pickup"])} '
                         f'(was {ts.format_time(r["pickup_time"])}). Revised ETA: about {d["revised_eta"]} minutes.')
            elif status == 'waiting':
                ui.label(f'You chose to keep waiting for shuttle {r["shuttle_id"]}. '
                         f'Updated pickup: {ts.format_time(r["pickup_time"])}. '
                         f'ETA: about {r["eta_minutes"]} minutes (simulated).')
            elif status == 'arrived':
                ui.label(f'Your shuttle has arrived at {r["pickup_stop"]} ({r["bay"]}). ETA: 0 minutes.')
            elif status == 'boarded':
                ui.label(f'You are on board shuttle {r["shuttle_id"]} to {r["destination"]}.')

        help_request = app.storage.user.get('help_request')
        if help_request:
            with ui.column().classes('status-box w-full gap-0'):
                ui.label('Assistance').classes('status-title')
                ui.label(help_request)

        # Actions for the current status come first, so they are easy to reach
        if status in ('scheduled', 'waiting'):
            self.render_on_the_way_actions(r)
        elif status == 'delayed':
            self.render_delay_options(r)
        elif status == 'arrived':
            self.render_boarding_ready(r)
        elif status == 'boarded':
            self.render_boarded(r)

        with ui.row().classes('w-full gap-4 flex-col md:flex-row items-stretch no-wrap'):
            # Shuttle and reservation details
            with ui.card().classes('w-full md:w-5/12 gap-3'):
                ui.label('Reservation').classes('card-title')
                with ui.element('div').classes('facts'):
                    for label, value in (
                        ('Shuttle', r['shuttle_id']),
                        ('Route', r['route']),
                        ('Confirmation', r['confirmation']),
                        ('Date', ts.format_date(r['date'])),
                        ('Pickup stop', f'{r["pickup_stop"]} ({r["bay"]})'),
                        ('Pickup time', ts.format_time(r['pickup_time'])),
                        ('Destination', f'{r["destination"]} (arrive about {ts.format_time(r["arrival_time"])})'),
                        ('Wheelchair space', ts.wheelchair_space_text(r)),
                        ('Accessibility needs', ', '.join(r['needs']) or 'none'),
                    ):
                        ui.label(label).classes('fact-label')
                        ui.label(value).classes('fact-value')

            # Directions + route preview
            with ui.card().classes('w-full md:flex-1 gap-3'):
                ui.label('Accessible pickup directions (simulated)').classes('card-title')
                ui.label(ts.pickup_directions(r)).classes('body-text')
                ui.element('div').classes('divider')
                route_preview(r['pickup_stop'], r['destination'], r['shuttle_id'], r['bay'])

    # --------------------------------------------------------- on the way
    def render_on_the_way_actions(self, r: dict):
        with ui.card().classes('w-full gap-3'):
            ui.label('Shuttle status').classes('card-title')
            ui.label('Status updates are simulated. Press Refresh shuttle status to get the next update.') \
                .classes('small muted')

            if r['status'] == 'scheduled':
                with ui.column().classes('demo-controls w-full gap-1'):
                    ui.label('Reviewer demo control (simulated)').classes('eyebrow')
                    ui.radio(
                        mock_data.STATUS_SCENARIOS,
                        value=r.get('scenario', 'on_time'),
                        on_change=lambda e: ts.update_reservation(scenario=e.value),
                    ).props('aria-label="What the next status refresh shows"')
                    ui.label('Choose what the next refresh shows, then press Refresh shuttle status.') \
                        .classes('small muted')

            with ui.row().classes('gap-2'):
                ui.button('Refresh shuttle status', icon='sym_r_refresh', on_click=self.refresh_status)
                ui.button('Request assistance', icon='sym_r_support_agent',
                          on_click=self.request_assistance).props('outline')
                ui.button('Cancel trip', on_click=self.confirm_cancel).props('outline color=negative')

    def refresh_status(self):
        r = ts.get_reservation()
        if not r:
            self.render()
            return

        if r['status'] == 'waiting' or r.get('scenario', 'on_time') == 'on_time':
            ts.update_reservation(status='arrived', eta_minutes=0)
            ui.notify('Your shuttle has arrived', type='positive')
            self.render()
            return

        delay = mock_data.DELAY
        r = ts.update_reservation(status='delayed', delay={
            'reason': delay['reason'],
            'detail': delay['detail'],
            'minutes': delay['delay_minutes'],
            'revised_pickup': ts.add_minutes(r['pickup_time'], delay['delay_minutes']),
            'revised_eta': r['eta_minutes'] + delay['delay_minutes'],
        })
        self.render()
        self.open_status_dialog()

    # --------------------------------------------------------------- delay
    def delay_option_buttons(self, after=None):
        def run(action):
            if after:
                after()
            action()

        with ui.column().classes('w-full gap-2'):
            # One primary action; the other choices are neutral so the safest option stands out
            ui.button('Keep waiting', icon='sym_r_schedule',
                      on_click=lambda: run(self.keep_waiting)).classes('w-full btn-lg')
            ui.button('Switch to another shuttle', icon='sym_r_swap_horiz',
                      on_click=lambda: run(self.switch_shuttle)).props('outline').classes('w-full btn-lg')
            ui.button('Request assistance', icon='sym_r_support_agent',
                      on_click=lambda: run(self.request_assistance)).props('outline').classes('w-full btn-lg')
            ui.button('Cancel trip', on_click=lambda: run(self.confirm_cancel)) \
                .props('outline color=negative').classes('w-full btn-lg')

    def render_delay_options(self, r: dict):
        with ui.card().classes('w-full gap-3'):
            ui.label('What would you like to do?').classes('card-title')
            self.delay_option_buttons()

    def open_status_dialog(self):
        """Status Update dialog. It has no close button: the passenger picks an option."""
        r = ts.get_reservation()
        if not r or r['status'] != 'delayed':
            return
        d = r['delay']
        with self.dialog_host, ui.dialog().props('persistent') as dialog, ui.card().classes('w-full max-w-lg gap-3'):
            ui.label('Status update: shuttle delayed').classes('section-title')
            with ui.column().classes('status-box status-box-warning w-full gap-1'):
                ui.label(f'Shuttle {r["shuttle_id"]} is delayed about {d["minutes"]} minutes.') \
                    .classes('status-title')
                ui.label(f'Reason: {d["reason"]}. {d["detail"]}')
                ui.label(f'Revised pickup: {ts.format_time(d["revised_pickup"])}. '
                         f'Revised ETA: about {d["revised_eta"]} minutes.')
            self.delay_option_buttons(after=dialog.close)
        dialog.open()

    def keep_waiting(self):
        r = ts.get_reservation()
        d = r['delay']
        ts.update_reservation(status='waiting', pickup_time=d['revised_pickup'],
                              arrival_time=ts.add_minutes(d['revised_pickup'], r['ride_minutes']),
                              eta_minutes=d['revised_eta'])
        ui.notify('Keeping your shuttle. Pickup time updated.')
        self.render()

    def switch_shuttle(self):
        r = ts.get_reservation()
        no_replacement = r.get('scenario') == 'delay_no_replacement'
        rep = mock_data.REPLACEMENT_SHUTTLE

        with self.dialog_host, ui.dialog() as dialog, ui.card().classes('w-full max-w-lg gap-3'):
            def back():
                dialog.close()
                self.open_status_dialog()

            if no_replacement:
                ui.label('No replacement available').classes('section-title')
                with ui.column().classes('status-box status-box-error w-full gap-1'):
                    ui.label('Status: No accessible replacement shuttle is available right now.') \
                        .classes('status-title')
                    ui.label(f'Your reservation on shuttle {r["shuttle_id"]} is unchanged.')
                ui.label('You can request assistance, cancel the trip, or go back and keep waiting.') \
                    .classes('body-text')
                with ui.row().classes('w-full gap-2'):
                    ui.button('Request assistance',
                              on_click=lambda: (dialog.close(), self.request_assistance()))
                    ui.button('Cancel trip', on_click=lambda: (dialog.close(), self.confirm_cancel())) \
                        .props('outline color=negative')
                    ui.button('Go back', on_click=back).props('outline')
            else:
                pickup = ts.add_minutes(r['original_pickup_time'], rep['pickup_after_original_minutes'])
                ui.label('Accessible replacement shuttle').classes('section-title')
                ui.label(f'Shuttle {rep["shuttle_id"]} · {rep["route"]}').classes('muted')
                with ui.element('div').classes('facts'):
                    for label, value in (
                        ('Pickup', f'{r["pickup_stop"]} ({rep["bay"]}) at {ts.format_time(pickup)}'),
                        ('ETA', f'About {rep["eta_minutes"]} minutes (simulated)'),
                        ('Wheelchair space', f'Available ({rep["wheelchair_spaces_open"]} open)'),
                    ):
                        ui.label(label).classes('fact-label')
                        ui.label(value).classes('fact-value')
                ui.label(f'Your current shuttle {r["shuttle_id"]} stays reserved unless you confirm.') \
                    .classes('small body-text')
                with ui.row().classes('w-full justify-end gap-2'):
                    ui.button('Go back', on_click=back).props('outline')
                    ui.button('Confirm switch', on_click=lambda: self.confirm_switch(pickup, dialog))
        dialog.open()

    def confirm_switch(self, pickup: str, dialog):
        r = ts.get_reservation()
        rep = mock_data.REPLACEMENT_SHUTTLE
        ts.update_reservation(
            switched_from=r['shuttle_id'],
            shuttle_id=rep['shuttle_id'],
            route=rep['route'],
            bay=rep['bay'],
            pickup_time=pickup,
            arrival_time=ts.add_minutes(pickup, r['ride_minutes']),
            eta_minutes=rep['eta_minutes'],
            status='scheduled',
            scenario='on_time',  # the replacement arrives on time on the next refresh
            delay=None,
        )
        dialog.close()
        ui.notify(f'Switched to shuttle {rep["shuttle_id"]}', type='positive')
        self.render()

    def request_assistance(self):
        ui.navigate.to('/help')

    # -------------------------------------------------------------- cancel
    def confirm_cancel(self):
        r = ts.get_reservation()
        if not r:
            self.render()
            return

        with self.dialog_host, ui.dialog() as dialog, ui.card().classes('w-full max-w-lg gap-3'):
            def keep():
                dialog.close()
                self.open_status_dialog()  # back to the delay options if still delayed

            ui.label('Cancel this trip?').classes('section-title')
            ui.label(f'Shuttle {r["shuttle_id"]} from {r["pickup_stop"]} to {r["destination"]}, '
                     f'pickup {ts.format_time(r["pickup_time"])} on {ts.format_date(r["date"])}.').classes('body-text')
            ui.label('Your wheelchair space will be released. This cannot be undone.') \
                .classes('status-box status-box-warning w-full')
            with ui.row().classes('w-full justify-end gap-2'):
                ui.button('Keep my trip', on_click=keep).props('outline')
                ui.button('Yes, cancel trip', on_click=lambda: self.do_cancel(dialog)) \
                    .props('color=negative')
        dialog.open()

    def do_cancel(self, dialog):
        r = ts.get_reservation()
        dialog.close()
        if r:
            ts.end_trip('cancelled', f'Your trip on shuttle {r["shuttle_id"]} from {r["pickup_stop"]} to '
                                     f'{r["destination"]} ({r["confirmation"]}) was cancelled.')
        app.storage.user['help_request'] = None
        ui.notify('Trip cancelled')
        self.render()

    # ------------------------------------------------------------ boarding
    def render_boarding_ready(self, r: dict):
        b = mock_data.BOARDING
        with ui.card().classes('w-full gap-3'):
            ui.label('Boarding ready').classes('card-title')
            ui.label(f'Check the shuttle number: board only shuttle {r["shuttle_id"]}.').classes('font-semibold')
            with ui.element('div').classes('facts'):
                for label, value in (
                    ('Ramp', b['ramp']),
                    ('Wheelchair space', b['wheelchair_space'] if 'Wheelchair' in r['needs'] else 'Available if needed'),
                    ('Securement', b['securement']),
                    ('Boarding hold', f'The shuttle will wait up to {ts.boarding_hold_minutes(r)} minutes.'),
                ):
                    ui.label(label).classes('fact-label')
                    ui.label(value).classes('fact-value')
            with ui.row().classes('gap-2'):
                ui.button("I'm on board - confirm boarding", icon='sym_r_check_circle',
                          on_click=self.confirm_boarding).classes('btn-lg')
                ui.button('Request assistance', icon='sym_r_support_agent',
                          on_click=self.request_assistance).props('outline').classes('btn-lg')

    def confirm_boarding(self):
        ts.update_reservation(status='boarded')
        ui.notify('Boarding confirmed', type='positive')
        self.render()

    def render_boarded(self, r: dict):
        with ui.card().classes('w-full gap-3'):
            ui.label('Boarding confirmed').classes('card-title')
            ui.label(f'Your wheelchair space is secured on shuttle {r["shuttle_id"]}. '
                     f'Estimated arrival at {r["destination"]}: {ts.format_time(r["arrival_time"])}.').classes('body-text')
            ui.label('In-ride tracking, drop-off, and trip feedback are outside this demo.').classes('small muted')
            ui.button('Finish demo and plan another trip', on_click=self.finish_trip).classes('self-start')

    def finish_trip(self):
        r = ts.get_reservation()
        if r:
            ts.end_trip('completed', f'You boarded shuttle {r["shuttle_id"]} to {r["destination"]}.')
        app.storage.user['help_request'] = None
        ui.navigate.to('/plan-trip')
