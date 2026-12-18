from nicegui import app, ui
from styles import help_page_style
from components.header import create_header
from components.assistance_request_dialogs import AssistanceRequestDialogs
from simulation.help import ASSISTANCE_AVAILABILITY

class HelpPage:
    def __init__(self) -> None:
        create_header(self.__class__.__name__)
        self.selected_issue = None
        self.selected_method = None
        self.dialogs = AssistanceRequestDialogs(self._select_issue, self._select_support_method)
        self.__create_content()

    # Update the selected issue
    def _select_issue(self, issue):
        self.selected_issue = issue
        self.issue_button.set_text(issue)

    def _select_support_method(self, method):
        self.selected_method = method
        self.method_button.set_text(method)

    # Submit the assistance request
    def _confirm_request(self):
        # Make sure an issue has been selected
        if self.selected_issue is None:
            ui.notify('Please select an issue', type='warning')
            return
        # Make sure a support method has been selected
        if self.selected_method is None:
            ui.notify('Please select a support method', type='warning')
            return
        # Simulate agent availability
        agent_available = ASSISTANCE_AVAILABILITY.get(
            self.selected_method, False
        ) # random.choice([True, False])
        # Agent is available
        if agent_available:
            self.dialogs.show_agent_connected(self.selected_issue,self.selected_method)
        # Agent is unavailable
        else:
            self.dialogs.show_failed_connection(self.selected_issue,self.selected_method)

    def __create_content(self):
        ui.add_css(help_page_style)

        # Main assistance card
        with ui.card().classes('solo-panel w-[95%] self-center items-center rounded-lg p-8 gap-4 mt-4 bg-gray-300'):
            # Page title
            ui.label('Request Assistance').classes(
                'text-3xl font-bold flex-1'
            )

            # Page description
            ui.label(
                'Specify your problem and request virtual or physical support'
            ).classes('text-lg text-gray-600 text-center flex-1')

            # Issue selection
            self.issue_button = ui.button('Select Issue',on_click=self.dialogs.open_issue_dialog
            ).props('outline no-caps icon-right=expand_more align=between color=grey-7'
            ).classes('w-full max-w-72 h-fit bg-white rounded-md text-black font-normal flex-1').style('color: #212121 !important;')

            # Support method selection
            self.method_button = ui.button('Select Support Method',on_click=self.dialogs.open_support_dialog
            ).props('outline no-caps icon-right=expand_more align=between color=grey-7'
            ).classes('w-full max-w-72 h-fit bg-white rounded-md text-black font-normal flex-1').style('color: #212121 !important;')

            # Confirm assistance request
            ui.button('Confirm Request', on_click=self._confirm_request ) \
            .classes('solo-primary w-full text-md md:text-xl rounded-lg flex-1')
