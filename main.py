import os
from dotenv import load_dotenv
from nicegui import app, ui
from styles import body_html, global_style, head_html
from pages import login, plan_trip, my_trip, help

# Self-drawn campus base map (built by tools/build_map.py)
app.add_static_files('/static', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static'))

@ui.page('/login')
def login_page():
    login.LoginPage()

@ui.page('/help')
def help_page():
    help.HelpPage()

@ui.page('/plan-trip')
def plan_trip_page():
    plan_trip.PlanTripPage()

@ui.page('/my-trip')
def my_trip_page():
    my_trip.MyTripPage()

@ui.page('/')
def home_page():
    username = app.storage.user.get('username')

    if not username:
        ui.navigate.to('/login')
        return

    else: 
        ui.navigate.to('/plan-trip')

if __name__ in ["__main__", "__mp_main__"]:
    load_dotenv()
    if not os.getenv('STO_SECRET'):
        raise SystemExit('STO_SECRET is not set. Add it to a .env file or the environment (see README).')

    # Added before ui.run so the shared CSS also applies when reload is off (ui.run blocks then)
    ui.add_head_html(head_html, shared=True)
    ui.add_body_html(body_html, shared=True)
    ui.add_css(global_style, shared=True)
    ui.run(
        title='SoloTranspo',
        storage_secret=os.getenv('STO_SECRET'),
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', '8080')),
        reload=os.getenv('STO_RELOAD', 'true').lower() == 'true',
    )
