from typing import Optional

from PyQt6 import QtGui, QtWidgets

from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus
from discogsrenamer.gui.utils import resource_path


class Toolbar(QtWidgets.QToolBar):

    def __init__(
        self,
        auth_manager: AuthManager,
        parent: Optional[QtWidgets.QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._auth_manager = auth_manager

        self._init_ui()

    def _init_ui(self) -> None:
        # Create an Authentication action
        self.authentication_action = QtGui.QAction(
            QtGui.QIcon(
                resource_path("discogsrenamer/gui/icons/user_unauthenticated.svg")
            ),
            "Authenticate against your Discogs account",
            self,
        )

        # Create a Settings action
        self.settings_action = QtGui.QAction(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/settings.svg")),
            "Settings",
            self,
        )

        # Create an About action
        self.about_action = QtGui.QAction(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/about.svg")),
            "About the application",
            self,
        )

        # Create a file path label and set its font
        user_name_font = QtGui.QFont()
        user_name_font.setBold(True)
        user_name_font.setPointSize(12)

        self.user_name = QtWidgets.QLabel()
        self.user_name.setFont(user_name_font)

        # Set the user before connecting to auth updates
        self.set_user_authenticated_icon(
            AuthenticationResult(AuthStatus.UNAUTHENTICATED, "", "Unauthenticated")
        )
        self._auth_manager.auth_changed.connect(self.set_user_authenticated_icon)

        # Spacer to push file write button to the right of the toolbar
        toolbar_spacer = QtWidgets.QWidget()
        toolbar_spacer.setSizePolicy(
            QtWidgets.QSizePolicy(
                QtWidgets.QSizePolicy.Policy.Expanding,
                QtWidgets.QSizePolicy.Policy.Expanding,
            )
        )

        # Add all the actions to the tool bar
        self.addAction(self.authentication_action)  # type: ignore[call-overload]
        self.addWidget(self.user_name)
        self.addWidget(toolbar_spacer)
        self.addAction(self.settings_action)  # type: ignore[call-overload]
        self.addAction(self.about_action)  # type: ignore[call-overload]

    # # Called externally to set the file path label
    # def set_file_path_label(self, file_path: Path) -> None:
    #     self.open_file_label.setText(str(file_path))

    def set_user_authenticated_icon(
        self, authentication_result: AuthenticationResult
    ) -> None:
        authenticated_user = authentication_result.username
        if authenticated_user:
            icon = QtGui.QIcon(
                resource_path("discogsrenamer/gui/icons/user_authenticated.svg")
            )
        else:
            icon = QtGui.QIcon(
                resource_path("discogsrenamer/gui/icons/user_unauthenticated.svg")
            )
        self.user_name.setText(authenticated_user)
        self.authentication_action.setIcon(icon)
