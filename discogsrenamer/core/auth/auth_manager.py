from PyQt6 import QtCore
from discogsrenamer.core.auth.token_manager import TokenManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus


class AuthManager(QtCore.QObject):
    user_changed = QtCore.pyqtSignal(object)

    def __init__(self, token_manager: TokenManager | None = None) -> None:
        super().__init__()
        self._token_manager = token_manager or TokenManager()
        self._user: str | None = None

    def get_token(self):
        return self._token_manager.load_token()

    def verify_saved_token(self) -> AuthenticationResult:
        token = self.get_token()
        if token is None:
            return AuthenticationResult(
                AuthStatus.UNAUTHENTICATED, None, "Unauthenticated"
            )
        return self._token_manager.verify_token(token)

    @property
    def user(self) -> str | None:
        return self._user

    def set_user(self, user: str | None) -> None:
        self._user = user
        self.user_changed.emit(user)
