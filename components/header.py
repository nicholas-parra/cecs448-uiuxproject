from nicegui import app, ui

NAV_ITEMS = [
    ('PlanTripPage', 'Plan trip', '/plan-trip', 'sym_r_route'),
    ('MyTripPage', 'My trip', '/my-trip', 'sym_r_directions_bus'),
    ('HelpPage', 'Help', '/help', 'sym_r_support_agent'),
]


def logout():
    app.storage.user.clear()
    ui.navigate.to('/login')


def create_header(page_name: str):
    username = app.storage.user.get('username')

    with ui.header().classes('app-header'):
        with ui.row().classes('app-bar items-center justify-between gap-3 no-wrap'):
            # Brand
            with ui.row().classes('items-center gap-3 no-wrap'):
                with ui.element('div').classes('brand-tile'):
                    ui.icon('sym_r_departure_board', size='22px')
                ui.label('SoloTranspo').classes('brand-name gt-xs')

            # Main navigation (same links on every page; current page is marked)
            with ui.element('nav').props('aria-label="Main navigation"'):
                with ui.element('div').classes('segmented'):
                    for name, label, path, icon in NAV_ITEMS:
                        with ui.link(target=path).classes('nav-link') as link:
                            ui.icon(icon).classes('gt-xs')
                            ui.label(label)
                        if name == page_name:
                            link.props('aria-current=page')

            # Identity and sign out
            with ui.row().classes('items-center gap-2 no-wrap'):
                if username:
                    with ui.element('div').classes('identity-pill gt-sm'):
                        with ui.element('div').classes('identity-mark'):
                            ui.icon('sym_r_person', size='18px')
                        ui.label(username)
                    ui.button('Log out', icon='sym_r_logout', on_click=logout) \
                        .props('outline aria-label="Log out"').classes('icon-only-xs')
                else:
                    ui.label('Not signed in').classes('muted small gt-sm')
                    ui.button('Sign in', on_click=lambda: ui.navigate.to('/login')).props('outline')
