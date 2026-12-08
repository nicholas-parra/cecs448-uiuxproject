from nicegui import app, ui
from styles import login_page_style

class LoginPage:
    def __init__(self) -> None:
        self.__create_content()

    def __log_in(self) -> None:
        username_value = self.username.value.strip()
        password_value = self.password.value

        if not username_value or not password_value:
            self.error.set_text('Enter a username and password (any values work in this demo).')
            return

        app.storage.user['username'] = username_value
        app.storage.user['is_guest'] = False
        ui.navigate.to('/')

    def __continue_as_guest(self) -> None:
        app.storage.user['username'] = 'Guest'
        app.storage.user['is_guest'] = True
        ui.navigate.to('/')

    def __create_content(self) -> None:
        ui.add_css(login_page_style)

        with ui.column().classes('login-wrap'):
            # Hero: the one pastel emphasis on this view
            with ui.column().classes('hero w-full gap-2'):
                with ui.row().classes('items-center gap-3'):
                    with ui.element('div').classes('brand-tile'):
                        ui.icon('sym_r_departure_board', size='22px')
                    ui.label('SoloTranspo').classes('brand-name')
                ui.label('Accessible campus rides').classes('page-title')
                ui.label('Reserve a wheelchair-accessible shuttle, find your stop, and board with confidence.') \
                    .classes('hero-copy')

            with ui.card().classes('w-full gap-3'):
                ui.label('Log in').classes('card-title')
                ui.label(
                    'Demo sign-in (simulated): no real accounts exist. Any username and password work, '
                    'for example username demo_rider and password demo123.'
                ).classes('small muted')

                self.username = ui.input(
                            label='Username',
                            placeholder='Type your username'
                        ).props('outlined').classes('w-full')

                self.password = ui.input(
                            label='Password',
                            placeholder='Type your password',
                            password=True,
                            password_toggle_button=True
                        ).props('outlined').classes('w-full')

                self.error = ui.label('').classes('small font-semibold text-negative').props('role=alert')
                self.password.on('keydown.enter', self.__log_in)

                ui.button('Log in', on_click=self.__log_in).classes('w-full btn-lg')
                ui.button('Create account (not available in demo)').props('disable outline').classes('w-full')
                ui.label('Account creation is outside this demo. Use Continue as guest or the demo sign-in.') \
                    .classes('small muted')

            with ui.card().classes('w-full gap-3'):
                ui.label('No account? Enter as a guest.').classes('body-text')
                ui.button('Continue as guest', icon='sym_r_arrow_forward', on_click=self.__continue_as_guest) \
                    .props('outline').classes('w-full')
