from PyQt6 import QtCore
from discogsrenamer.core.auth.token_manager import TokenManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus


class AuthManager(QtCore.QObject):
    auth_changed = QtCore.pyqtSignal(object)

    def __init__(self, token_manager: TokenManager | None = None) -> None:
        super().__init__()
        self._token_manager = token_manager or TokenManager()
        self._authentication_result = AuthenticationResult(
            AuthStatus.UNAUTHENTICATED, None, "Unauthenticated"
        )
        self._user: str | None = None

    @property
    def is_authenticated(self) -> bool:
        # False if there is no token or Discogs rejected it
        return self._authentication_result.status not in (
            AuthStatus.UNAUTHENTICATED,
            AuthStatus.REJECTED,
        )

    def get_token(self):
        return self._token_manager.load_token()

    def verify_saved_token(self) -> AuthenticationResult:
        token = self.get_token()
        if token is None:
            return AuthenticationResult(
                AuthStatus.UNAUTHENTICATED, None, "Unauthenticated"
            )
        else:
            result = self._token_manager.verify_token(token)
            self._set_result(result)
        return result

    def _set_result(self, result: AuthenticationResult) -> None:
        self._authentication_result = result
        self.auth_changed.emit(result)

    def invalidate(self, message: str) -> None:
        self._set_result(AuthenticationResult(AuthStatus.REJECTED, None, message))

    @property
    def user(self) -> str | None:
        return self._user

    def set_user(self, user: str | None) -> None:
        self._user = user
        self.auth_changed.emit(user)
