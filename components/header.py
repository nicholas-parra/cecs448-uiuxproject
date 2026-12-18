from nicegui import app, ui

def logout():
    app.storage.user.clear()
    ui.navigate.to('/login')

# Helper function to determine what page we're on in order to gray it out
def _tab(label: str, route: str, is_current: bool):
    has_reservation = bool(app.storage.user.get('reservation', ''))
    should_outline = " solo-current !bg-blue-700 !text-white !opacity-100" if is_current else " !bg-gray-300 !text-gray-700"

    # Grays out the current tab while leaving the other to still be navigable
    if is_current or \
        (route == '/plan-trip' and has_reservation) or \
        (route == '/my-trip' and not has_reservation):
        return ui.button(label) \
            .props('unelevated no-caps disable') \
            .classes("solo-nav rounded-full p-1.5 lg:pl-4 lg:pr-4 " \
                     "text-[0.625rem] lg:text-sm" + should_outline)

    return ui.button(label, on_click=lambda: ui.navigate.to(route)) \
        .props('unelevated no-caps') \
        .classes("solo-nav rounded-full !bg-white !text-gray-900 p-1.5 lg:pl-4 lg:pr-4 " \
                 "text-[0.625rem] lg:text-sm")

# Case that users tries to go to my trip without having already booked a trip
# def no_reservation_dialog():
#     with ui.dialog() as dialog:
#         with ui.card().classes('w-full max-w-xl rounded-xl bg-white p-6 gap-4'):
#             with ui.row().classes('items-center gap-2'):
#                 ui.icon('info', size='sm')
#                 ui.label('No Trip Reserved').classes('text-2xl font-bold')

#             ui.label(
#                 'You have not reserved a ride yet. '
#                 'Plan a trip to see its details here.'
#             ).classes('text-sm text-gray-700')

#             with ui.row().classes('w-full justify-center'):
#                 ui.button('OK', on_click=dialog.close) \
#                     .props('no-caps unelevated') \
#                     .classes('!bg-gray-800 text-white px-6 rounded-lg')
#     return dialog

def create_header(page_name: str):

    # Just better in case we change things later one we don't have to go looking through every use
    on_plan_trip = page_name == 'PlanTripPage'
    on_my_trip = page_name == 'MyTripPage'

    username = app.storage.user.get('username')

    with ui.header(elevated=True).classes('solo-header flex justify-around items-center px-0 lg:px-16 py-2 lg:py-4 text-gray-900 bg-violet-300'):
        # App "logo"
        # with ui.row().classes('flex-1 justify-start items-center'):
        ui.icon("departure_board").classes('flex-1 text-5xl lg:text-6xl')

        # App name and navigation/process hierarchy
        with ui.column().classes('shrink-0 items-center gap-2'):
            ui.label('SoloTranspo').classes('lg:text-5xl text-lg font-bold')

            # Main navigation
            with ui.row().classes("items-center gap-1 lg:gap-4"):
                _tab('Plan Trip', '/plan-trip', is_current=on_plan_trip)

                # Header now prohibits going to my trip page unless a reservation has been done
                # if app.storage.user.get('reservation'):
                _tab('My Trip', '/my-trip', is_current=on_my_trip)
                # else:
                #     dialog = no_reservation_dialog()
                #     ui.button('My Trip', on_click=dialog.open) \
                #         .props('unelevated no-caps') \
                #         .classes("px-4 solo-nav rounded-full")


        # Help/Logout
        with ui.row().classes('flex-1 justify-center items-center gap-1 lg:gap-4'):
            # I do not believe there is a reason that help button should disappear, keeping in case...
            # Help or Return Home button
            # if page_name == "PlanTripPage":
            #     ui.button('Help', on_click=lambda: ui.navigate.to('/help')).classes("px-4 rounded-full")
            # else:
            #     ui.button('Return', on_click=lambda: ui.navigate.back()).classes("px-4 rounded-full")

            # ui.button('Help', on_click=lambda: ui.navigate.to('/help')).classes("px-4 rounded-full")
            
            on_help_page = page_name == 'HelpPage'

            if username:
                # User icon/name and Log Out button
                    # with ui.row().classes("items-center font-bold"):
                ui.icon("account_circle").classes("text-xl lg:text-3xl")
                ui.label(username).classes("text-xs lg:text-base")
                with ui.row().classes("items-center gap-1"):
                    _tab('Help', '/help', on_help_page)
                    ui.button('Log Out', on_click=logout) \
                        .classes("solo-nav rounded-full !bg-white !text-gray-900 text-[0.625rem] lg:text-sm "
                                 + "p-1.5 lg:pl-4 lg:pr-4 text-nowrap") \
                        .props('unelevated no-caps')
            else:
                ui.label("Not logged in")
                ui.navigate.to('/')