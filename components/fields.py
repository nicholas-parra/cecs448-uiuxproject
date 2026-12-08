"""Custom form controls in the Aurora Glass style.

- SELECT_PROPS: shared props for every dropdown, so they all open the same
  custom glass menu (never the browser/OS picker or Quasar's phone dialog).
- DateField: a read-only field that shows a friendly date and opens a custom
  calendar popup instead of the browser's native date picker.
"""

from datetime import date

from nicegui import ui

SELECT_PROPS = ('outlined dense options-dense behavior=menu dropdown-icon=sym_r_expand_more '
                'popup-content-class=glass-menu transition-show=jump-down transition-hide=jump-up')


def friendly_date(iso: str | None) -> str:
    if not iso:
        return ''
    try:
        d = date.fromisoformat(iso)
    except ValueError:
        return iso
    today = date.today()
    prefix = 'Today, ' if d == today else 'Tomorrow, ' if (d - today).days == 1 else ''
    return f'{prefix}{d.strftime("%a, %b")} {d.day}'


class DateField:
    """Date field with a custom calendar. Stores 'YYYY-MM-DD' in store[key]."""

    def __init__(self, label: str, store: dict, key: str, on_change=None, earliest: date | None = None):
        self.store, self.key, self.on_change = store, key, on_change
        earliest = earliest or date.today()

        # The wrapper anchors the popup: clicking anywhere on the field opens it
        self.wrapper = ui.element('div').classes('w-full')
        with self.wrapper:
            self.input = ui.input(label=label, value=friendly_date(store.get(key))) \
                .props('outlined dense stack-label readonly aria-haspopup=dialog') \
                .classes('date-field cursor-pointer w-full')
            with ui.menu().props('anchor="bottom left" self="top left" :offset="[0, 8]" '
                                 'transition-show=jump-down transition-hide=jump-up') \
                    .classes('glass-menu calendar-menu') as self.menu:
                # Past days are disabled (QDate compares 'YYYY/MM/DD' strings)
                self.calendar = ui.date(value=store.get(key), on_change=self._picked) \
                    .props(f'minimal no-unset first-day-of-week=0 '
                           f':options="d => d >= \'{earliest:%Y/%m/%d}\'"') \
                    .classes('calendar')
                with ui.row().classes('w-full justify-between items-center calendar-footer'):
                    ui.button('Today', on_click=lambda: self.calendar.set_value(date.today().isoformat())) \
                        .props('flat dense no-caps').classes('text-primary')
                    ui.button('Close', on_click=self.menu.close).props('flat dense no-caps')
        with self.input.add_slot('append'):
            ui.icon('sym_r_calendar_month').classes('text-primary')
        # Keyboard: Enter, Space, or Alt+Down opens the calendar
        self.input.on('keydown.enter', self.menu.open)
        self.input.on('keydown.space.prevent', self.menu.open)
        self.input.on('keydown.alt.down', self.menu.open)

    def _picked(self, e):
        if not e.value:
            return
        self.store[self.key] = e.value
        self.input.set_value(friendly_date(e.value))
        self.menu.close()
        if self.on_change:
            self.on_change()

    # Element-like helpers used by the page (validation and focus)
    def props(self, *args, **kwargs):
        self.input.props(*args, **kwargs)
        return self

    def run_method(self, *args):
        return self.input.run_method(*args)
