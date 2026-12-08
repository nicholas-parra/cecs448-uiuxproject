import asyncio

from nicegui import app, ui
from styles import help_page_style
from components.header import create_header
from components.fields import SELECT_PROPS
from data import mock_data
import trip_state as ts


class HelpPage:
    def __init__(self) -> None:
        create_header(self.__class__.__name__)
        self.request_count = 0
        self.__create_content()

    def __create_content(self):
        ui.add_css(help_page_style)
        reservation = ts.get_reservation()

        with ui.column().classes('w-full max-w-3xl mx-auto gap-4'):
            # Hero: the one pastel emphasis on this view
            with ui.column().classes('hero w-full gap-1'):
                ui.label('Help').classes('eyebrow')
                ui.label('Request assistance').classes('page-title')
                if reservation:
                    ui.label(
                        f'About your trip: shuttle {reservation["shuttle_id"]} from {reservation["pickup_stop"]} '
                        f'({reservation["bay"]}) to {reservation["destination"]}, '
                        f'pickup {ts.format_time(reservation["pickup_time"])}.'
                    ).classes('hero-copy')
                else:
                    ui.label('You do not have an active trip. You can still request help below.') \
                        .classes('hero-copy')

            with ui.row().classes('status-box w-full items-center gap-2 no-wrap'):
                ui.icon('sym_r_info', size='18px')
                ui.label('Simulated: this demo does not send real messages or contact anyone.')

            with ui.card().classes('w-full gap-3'):
                ui.label('Your request').classes('card-title')
                default_issue = None
                if reservation and reservation['status'] in ('delayed', 'waiting'):
                    default_issue = mock_data.HELP_ISSUES[0]

                self.issue = ui.select(mock_data.HELP_ISSUES, label='Issue', value=default_issue) \
                    .props(SELECT_PROPS).classes('w-full')
                self.support = ui.select(mock_data.HELP_SUPPORT_TYPES, label='Support needed') \
                    .props(SELECT_PROPS).classes('w-full')
                self.details = ui.textarea(label='Details (optional)',
                                           placeholder='For example: I am waiting at Bay A') \
                    .props('outlined').classes('w-full')

                with ui.column().classes('demo-controls w-full gap-1'):
                    ui.label('Reviewer demo control (simulated)').classes('eyebrow')
                    self.scenario = ui.radio(mock_data.HELP_SCENARIOS, value='connects') \
                        .props('aria-label="Simulated support connection result"')

                self.error = ui.label('').classes('small font-semibold text-negative').props('role=alert')
                self.submit = ui.button('Confirm request', icon='sym_r_send',
                                        on_click=self.submit_request).classes('w-full btn-lg')

            self.result = ui.column().classes('w-full gap-2').props('aria-live=polite')

            if reservation:
                ui.button('Back to my trip', icon='sym_r_arrow_back',
                          on_click=lambda: ui.navigate.to('/my-trip')).props('outline').classes('self-start')

    async def submit_request(self):
        missing = []
        for element, message in ((self.issue, 'Choose an issue.'), (self.support, 'Choose the support you need.')):
            if not element.value:
                element.props(f'error error-message="{message}"')
                missing.append(message)
            else:
                element.props(remove='error error-message')
        self.error.set_text(' '.join(missing))
        if missing:
            return

        self.request_count += 1
        reference = f'HLP-{2200 + self.request_count}'
        self.submit.disable()
        self.result.clear()
        with self.result:
            ui.label('Sending request (simulated)...').classes('status-box status-box-info w-full')
        await asyncio.sleep(1)
        self.submit.enable()
        self.result.clear()

        with self.result:
            if self.scenario.value == 'connects':
                agent = mock_data.HELP_AGENT
                text = (f'Request {reference} received (simulated). {agent["name"]} is connected and will '
                        f'respond about "{self.issue.value}" with "{self.support.value}" within '
                        f'{agent["response_minutes"]} minutes.')
                with ui.column().classes('status-box status-box-success w-full gap-1'):
                    ui.label('Status: Agent connected (simulated)').classes('status-title')
                    ui.label(text)
                app.storage.user['help_request'] = text
            else:
                fallback = mock_data.HELP_FALLBACK
                with ui.column().classes('status-box status-box-error w-full gap-1'):
                    ui.label('Status: Connection failed (simulated)').classes('status-title')
                    ui.label(f'Request {reference} could not reach campus support. Nothing was sent.')
                with ui.card().classes('w-full gap-3'):
                    ui.label('Fallback option').classes('card-title')
                    ui.label(f'{fallback["name"]}: phone {fallback["phone"]} (fictional number).') \
                        .classes('body-text')
                    self.van_result = ui.label('').props('role=status')
                    with ui.row().classes('gap-2'):
                        ui.button('Request accessible van (simulated)', on_click=self.request_van)
                        ui.button('Try again', icon='sym_r_refresh', on_click=self.submit_request).props('outline')
                app.storage.user['help_request'] = (
                    f'Request {reference} failed to connect (simulated). Fallback: {fallback["name"]}.'
                )

    def request_van(self):
        fallback = mock_data.HELP_FALLBACK
        reservation = ts.get_reservation()
        where = f' at {reservation["pickup_stop"]}' if reservation else ''
        text = (f'Accessible van requested (simulated). {fallback["name"]} expects to arrive{where} '
                f'in about {fallback["van_eta_minutes"]} minutes.')
        self.van_result.set_text(text)
        app.storage.user['help_request'] = text
        ui.notify('Accessible van requested (simulated)')
