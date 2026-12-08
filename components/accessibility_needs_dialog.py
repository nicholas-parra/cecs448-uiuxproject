from nicegui import ui

class AccessibilityNeedsDialog:
    NEED_OPTIONS = [
        (
            'Wheelchair',
            'For riders who use a wheelchair for mobility',
        ),
        (
            'Mobility aid',
            'For riders who use a cane, walker, or other mobility aid',
        ),
        (
            'Extra boarding time',
            'For riders who require extended time (+10 minutes) to board/exit the shuttle',
        ),
        (
            'Service animal',
            'For riders traveling with a service animal',
        ),
        (
            'Other',
            'Describe any other assistance you need',
        ),
    ]

    def __init__(self, on_done, selected=None):
        self.on_done = on_done # Callback to modify Plan Trip page when "Done" is clicked
        self.selected = set(selected or []) # Set of persisted selections
        self.draft = set() # Set of current selections, which are persisted on confirmation
        
        self.__create_content()

    def __create_content(self):
        with ui.dialog() as self.dialog:
            with ui.card().classes('w-full max-w-lg gap-3'):
                ui.label('Select accessibility needs').classes('section-title')

                self.search = ui.input(
                    label='Search accessibility needs',
                    placeholder='For example: wheelchair',
                    on_change=self.__update_shown_options,
                ).props('outlined dense').classes('w-full')

                self.options_container = ui.column().classes('w-full max-h-1/2 overflow-y-auto gap-1')

                with ui.row().classes('w-full justify-end gap-2'):
                    ui.button('Cancel', on_click=self.dialog.close).props('outline')
                    ui.button('Clear', on_click=self.__clear).props('outline')
                    ui.button('Done', on_click=self.__done)

        self.__update_shown_options() # Populate with *all* needs (no search input value)

    # Populate needs shown to user based on search input value
    # Called whenever there is a change to search input value
    def __update_shown_options(self):
        q = self.search.value.lower()
        self.options_container.clear()

        with self.options_container:
            matches = [
                (name, desc) for name, desc in self.NEED_OPTIONS
                    if (q in name.lower() or q in desc.lower())
            ]

            def toggle_selection(name, checked):
                if checked:
                    self.draft.add(name)
                else:
                    self.draft.discard(name)

            if not matches:
                ui.label('No matching needs.').classes('muted p-2')

            for name, description in matches:
                with ui.row().classes('w-full items-start gap-2 py-1 no-wrap'):
                    ui.checkbox(
                        text=name,
                        value=name in self.draft,
                        # Added item=name parameter to properly create closure for callback
                        on_change=lambda e, item=name: toggle_selection(item, e.value)
                    )

                    ui.label(description).classes('small muted pt-2')

    # Called from *outside* by PlanTrip ('+ Add Accessibility Need' button)
    # Allows us to reopen dialog without having to reinitialize
    def open(self):
        self.draft = set(self.selected) # Start with choices previously selected
        self.search.set_value('') # Clear search for full list of options
        self.__update_shown_options()
        self.dialog.open()

    def remove_need(self, need):
        self.selected.discard(need)
        self.on_done(self.selected)

    # Clear selections and update checkboxes
    def __clear(self):
        self.draft.clear()
        # Need to call update_shown_options because no change to search input
        self.__update_shown_options()

    # Close dialog without discarding memory for variables
    def __done(self):
        self.selected = set(self.draft)
        self.on_done(self.selected)
        self.dialog.close()