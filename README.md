# CECS 448 Semester Project - UI/UX Design

**SoloTranspo** is a working demo of the passenger experience for a fictional,
wheelchair-accessible autonomous campus shuttle. A passenger plans and
reserves an accessible ride, finds the pickup stop, identifies the shuttle,
boards safely, and recovers when the shuttle is delayed or unavailable.

All data and responses are **fictional and simulated in local code**. There is
no database, real sign-in, live shuttle feed, online map service, GPS, live
routing, or real support messaging.

## Team Members

- Nicholas Parra
- David Gerges
- Javier Salamanca
- Samuel Garcia

## Tools and Dependencies

- Python 3.10 or newer (developed with Python 3.14)
- [NiceGUI](https://nicegui.io) 4.1 (uses Quasar, Vue, and Tailwind)
- python-dotenv

Both packages are listed in `requirements.txt`.

## Setup and Run (Windows PowerShell)

1. Clone the repository and open PowerShell in the project folder.
2. Create and activate a virtual environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project folder with a `STO_SECRET` value
   (copy `.env.example`). NiceGUI uses it to sign the per-visitor session
   storage; the app will not start without it. Do not commit `.env`.

   ```powershell
   Copy-Item .env.example .env
   ```

   Then edit `.env` and replace the placeholder with any long random string.

4. Start the app and open http://localhost:8080:

   ```powershell
   python main.py
   ```

On macOS/Linux the steps are the same, using `source .venv/bin/activate` and `cp`.

## Configuration (for hosting)

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `STO_SECRET` | Yes | none | Secret for NiceGUI's signed session storage |
| `PORT` | No | `8080` | Port to listen on (most free hosts set this) |
| `HOST` | No | `0.0.0.0` | Interface to bind |
| `STO_RELOAD` | No | `true` | Set to `false` in production to turn off auto-reload |

- Start command: `python main.py`
- Build command: `pip install -r requirements.txt`
- NiceGUI uses a WebSocket connection, so the host must support WebSockets.
- Session data is written to a local `.nicegui/` folder. On hosts with an
  ephemeral filesystem, active demo trips reset when the server restarts.

## Where the Mock Data Lives

All fictional data is in **`data/mock_data.py`**, with comments:

- `SERVICE_START`, `SERVICE_END`, `ARRIVE_BY_STEP_MINUTES`,
  `ARRIVE_BY_MIN_NOTICE_MINUTES`: the Arrive By choices
- `STOPS`: campus stops, their boarding bay, map coordinates, and the
  plain-text accessible pickup directions
- `RIDES_BY_DESTINATION`: which destinations return available rides, an
  alternative time, or no rides, and each shuttle's timing and wheelchair space
- `DELAY`, `REPLACEMENT_SHUTTLE`, `BOARDING`: the simulated disruption,
  replacement shuttle, and boarding details
- `HELP_*`: assistance issues, support types, the simulated agent, and the
  fallback service

Road-following route lines are in **`data/route_paths.py`**. That file is
generated; do not edit it by hand. If you move or add a stop in
`data/mock_data.py`, rebuild it (no extra packages needed):

```powershell
curl.exe -o campus.osm "https://api.openstreetmap.org/api/0.6/map?bbox=-118.124,33.772,-118.104,33.790"
python tools/build_routes.py campus.osm
```

The script finds the shortest drivable path on campus roads between every
pair of stops, respecting one-way streets. `campus.osm` is ignored by git.
Until the paths are rebuilt, a new stop pair falls back to a straight dashed line.

The campus base map is **`static/campus_map.svg`**, also generated, by
`tools/build_map.py` from the same `campus.osm` file. To restyle it (colors,
road widths, which buildings get labels, how strongly off-campus areas are
dimmed), edit `STYLE` and the constants at the top of that script and run:

```powershell
python tools/build_map.py campus.osm
```

Both the base map and the route overlay use `components/map_projection.py`, so
they always line up.

Per-visitor state (form values, active reservation, last cancelled trip) is
kept in NiceGUI's `app.storage.user` and handled in `trip_state.py`. Each
browser gets its own session, so several reviewers can run the demo at once.
Log Out clears that session.

## Project Layout

| File | Purpose |
| --- | --- |
| `main.py` | Routes (`/login`, `/plan-trip`, `/my-trip`, `/help`) and server settings |
| `pages/login.py` | Simulated demo sign-in and Continue as Guest |
| `pages/plan_trip.py` | Trip form, validation, ride results, reservation |
| `pages/my_trip.py` | Reservation details, status refresh, boarding, delay recovery, cancel |
| `pages/help.py` | Request Assistance form with simulated results |
| `components/header.py` | Shared header and navigation |
| `components/accessibility_needs_dialog.py` | Accessibility needs checklist |
| `components/route_preview.py` | CSULB map with stop markers and the road route (SVG overlay) |
| `components/map_projection.py` | Shared lat/lng-to-map projection |
| `components/fields.py` | Custom calendar field and shared dropdown settings |
| `static/campus_map.svg` | Generated campus base map |
| `trip_state.py` | Session storage, ride search, validation, time formatting |
| `data/mock_data.py` | All fictional data |
| `data/route_paths.py` | Generated road paths between stops |
| `tools/build_routes.py` | Offline script that generates `data/route_paths.py` |
| `tools/build_map.py` | Offline script that generates `static/campus_map.svg` |
| `styles.py` | Design tokens and shared CSS (Aurora Glass look) |

## Visual Design

The interface uses an "Aurora Glass" style: a light sky-to-lilac background,
frosted-glass cards, pill-shaped buttons and chips, cobalt (`#3563e9`) for
actions and selection, and Inter type. All tokens (colors, radii, shadows,
type sizes) are CSS variables at the top of `styles.py`, with reusable classes
such as `hero`, `card-title`, `eyebrow`, `facts`, `status-box-*`, and `pill-*`.

- Each page has one pastel hero (Log In, Plan Trip, My Trip, Help). On My Trip
  it shows the shuttle number, pickup time, and trip stage.
- Status is always written in words ("Status: ..."); the color tint only
  supports the text.
- Dropdowns and the trip date use custom glass popups instead of the browser's
  or phone's built-in pickers (`components/fields.py`). Every dropdown uses
  `SELECT_PROPS`; the chosen option shows a check mark. The calendar disables
  past days, rings today, and opens with a click, Enter, Space, or Alt+Down.
- Keyboard focus shows a 2px cobalt outline plus a soft ring. The reference's
  ring alone was too faint on glass, so this is a deliberate change.
- Icons are NiceGUI's built-in Material Symbols Rounded (no download). Inter
  loads from Google Fonts and falls back to Segoe UI or the system font offline.
- NiceGUI puts Quasar's `!important` rules in a CSS cascade layer, so the
  overrides that must win over Quasar sit in `@layer theme` at the end of
  `global_style`.

## Demo Walkthrough

Sign-in is simulated: click **Continue as guest**, or log in with any username
and password (for example `demo_rider` / `demo123`). Create Account is
disabled because accounts are outside the demo.

The default destination results (from `data/mock_data.py`):

| Destination | Result |
| --- | --- |
| Library, Hillside Village, Hillside Commons, Hillside Dining Hall, The Outpost Grill | Rides available by the requested time |
| Engineering 3 | Alternative ride arriving 20 minutes later |
| Student Union | No rides available (stop closed) |

No accessibility needs are selected by default. With **Wheelchair** added,
shuttle STO-07 on Library and Hillside Village shows "No wheelchair space
available" and cannot be selected. Remove the Wheelchair chip and search again
to make it selectable.

### Use Case 1: Plan, reserve, and board (routine)

1. On the Log In page click **Continue as guest**.
2. On Plan Trip, keep or set **Trip date** (today or later) and choose an
   **Arrive by** time from the list. Times are in 30-minute steps within the
   fictional service hours (6:00 AM to 11:30 PM). For today, the list starts
   at the first step at least 30 minutes from now; late at night no times are
   left, so pick tomorrow's date.
3. Click **Add accessibility need**, check **Wheelchair**, and click **Done**.
4. Under **Route**, choose a **Pickup** stop, or click **Use my location**
   (sets pickup to The Outpost Grill, simulated).
5. Choose **Library** in the **Destination** dropdown next to it. The CSULB
   map marks the pickup and drop-off and draws the shuttle route along campus
   roads.
6. Click **Confirm trip**. Available Rides lists STO-12 (reservable) and STO-07
   (not reservable for a wheelchair).
7. Click **Select ride** on STO-12, review the details, and click
   **Confirm reservation**. A "Ride reserved" confirmation appears.
8. Click **Go to my trip**. It shows the shuttle ID, pickup stop and bay,
   pickup time, ETA, wheelchair space, accessible directions, and route preview.
   Refresh the browser to confirm the reservation is still there.
9. Leave the demo control on **Shuttle arrives on time** and click
   **Refresh shuttle status**. The status becomes "Arrived - boarding ready" with
   ramp, wheelchair space, and securement details.
10. Click **I'm on board - confirm boarding**. The status becomes "Boarding
    confirmed". **Finish demo and plan another trip** ends the demo trip.

Other booking outcomes: choose **Engineering 3** (alternative time, can be
reserved) or **Student Union** (no rides, with **Change trip details** and
**Get help**). Leaving fields empty, choosing a past date, or choosing the same
pickup and destination shows an error next to each field and a summary above
Confirm Trip.

### Use Case 2: Recover from a delayed or unavailable shuttle (high-stress)

Start with an active reservation (steps 1-8 above), on **My trip**.

1. In **Reviewer demo control (simulated)**, choose
   **Shuttle is delayed (replacement available)**.
2. Click **Refresh shuttle status**. A "Status update" dialog names the delay
   ("Unexpected obstruction on the route"), the revised pickup time, and ETA,
   with four choices. The same choices stay on the page.
3. Try each branch:
   - **Keep waiting**: keeps the same shuttle, updates pickup time and ETA.
     Click **Refresh shuttle status** again to reach Boarding Ready, then
     confirm boarding.
   - **Switch to another shuttle**: shows replacement STO-21 at Bay B.
     **Confirm switch** updates My Trip (shuttle, bay, pickup time,
     directions, and route preview). **Go back** keeps the current shuttle.
   - **Request assistance**: opens Help with the issue pre-filled. Choose
     **Support needed** and click **Confirm request**.
   - **Cancel trip**: opens a confirmation. **Keep my trip** leaves the ride
     unchanged. **Yes, cancel trip** clears the reservation and shows
     "Trip cancelled". Refreshing the page does not bring it back, and
     **Plan a trip** lets you book again. This works as a guest.
4. **No replacement available:** before step 2, choose
   **Shuttle is delayed (no replacement available)**. Switch to Another Shuttle
   then reports that no accessible replacement exists and offers Request
   Assistance, Cancel Trip, or Go Back.
5. **Help outcomes:** on the Help page (from the navigation or a trip), the
   demo control selects **Support connects** (simulated agent connected) or
   **Connection fails** (failure message plus the fictional Campus Accessible
   Van Service fallback, **Request accessible van (simulated)**, and
   **Try again**). Help works without an active trip.

## Scope Notes

- In-ride tracking, drop-off, and post-trip feedback are outside these two
  demo flows. The My Trip stage list marks them "not in this demo".
- The route preview is a self-drawn CSULB map: a static SVG built offline from
  OpenStreetMap data, with stops and the route drawn on top. It uses no map
  service, tiles, or API key and works without internet access. Library,
  Student Union, Engineering 3, and the Outpost use OpenStreetMap locations;
  the three Hillside stops are prototype names placed in the campus residence
  area on Beach Drive. The map shows the whole campus as a fixed image (no
  panning or zooming), and everything outside the OpenStreetMap campus outline
  is dimmed (`CAMPUS_OUTLINE` and `CAMPUS_BOUNDS` in `data/mock_data.py`).
  Stops that are not part of the current trip are dimmed too. The blue route
  line follows real campus roads (shortest drivable path, precomputed
  offline), but it is not live shuttle routing or tracking. Stops inside the
  car-free campus core, such as the Student Union, connect to the nearest road
  with a dotted walking line, so some routes loop around campus. The pickup
  directions are fictional. A text summary is always shown beside the map.
- Map data is © OpenStreetMap contributors (ODbL); the attribution is drawn
  on the map.
- Assignment 4 asks which Assignment 2 use case is omitted when two are
  implemented. **Team: confirm this from Assignment 2 and fill it in here.**
- Deployment URL and deployed testing results: **to be added by the team
  after deployment.**
