from discogsrenamer.gui.dialogs.token_dialog_gui import TokenDialogGui
from discogsrenamer.core.auth.auth_manager import AuthManager


class TokenDialog:

    def __init__(self, auth_manager: AuthManager) -> None:

        self._auth_manager = auth_manager
        self._ui = TokenDialogGui()
        self._ui.token_lineedit.setText(self._auth_manager.get_token())
        self._ui.set_authentication_state(self._auth_manager.result)
        self._auth_manager.auth_changed.connect(self._ui.set_authentication_state)

        self._init_connections()

        self._ui.exec()

    # Link GUI widgets to the functions
    def _init_connections(self) -> None:
        self._ui.save_button.clicked.connect(self._save_token)
        self._ui.close_button.clicked.connect(self._ui.close_dialog)

    # Save the token
    def _save_token(self) -> None:
        token = self._ui.token_lineedit.text()
        self._auth_manager.save_token(token)
        self._auth_manager.verify_saved_token()
