from PyQt6 import QtGui, QtCore

from pytestqt.qtbot import QtBot
from pytest import fixture
from unittest.mock import MagicMock

from discogsrenamer.gui.toolbar import Toolbar
from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus
from discogsrenamer.gui.utils import resource_path


@fixture
def mock_auth_manager() -> MagicMock:
    auth = MagicMock(spec_set=AuthManager)
    auth.get_token.return_value = "mock_token"
    return auth


def test_set_user_authenticated_icon(
    qtbot: QtBot, mock_auth_manager: MagicMock
) -> None:
    toolbar = Toolbar(mock_auth_manager)
    qtbot.addWidget(toolbar)

    ICON_SIZE = QtCore.QSize(128, 128)

    authenticated_icon = (
        QtGui.QIcon(resource_path("discogsrenamer/gui/icons/user_authenticated.svg"))
        .pixmap(ICON_SIZE)
        .toImage()
    )
    unauthenticated_icon = (
        QtGui.QIcon(resource_path("discogsrenamer/gui/icons/user_unauthenticated.svg"))
        .pixmap(ICON_SIZE)
        .toImage()
    )

    # Authenticated result
    test_authentication_result = AuthenticationResult(
        AuthStatus.AUTHENTICATED, "Captain Test", "Authenticated"
    )

    current_icon = toolbar.authentication_action.icon().pixmap(ICON_SIZE).toImage()
    current_user = toolbar.user_name.text()

    # Initially, there should be no authenticated user
    assert current_icon == unauthenticated_icon
    assert current_user == ""

    toolbar.set_user_authenticated_icon(test_authentication_result)
    current_icon = toolbar.authentication_action.icon().pixmap(ICON_SIZE).toImage()
    current_user = toolbar.user_name.text()

    # After setting a user, the authenticated icon should be set
    assert current_icon == authenticated_icon
    assert current_user == "Captain Test"

    # Unauthenticated result
    test_authentication_result = AuthenticationResult(
        AuthStatus.UNAUTHENTICATED, "", "Unauthenticated"
    )

    toolbar.set_user_authenticated_icon(test_authentication_result)
    current_icon = toolbar.authentication_action.icon().pixmap(ICON_SIZE).toImage()
    current_user = toolbar.user_name.text()

    # Now the unauthenticated icon should be set
    assert current_icon == unauthenticated_icon
    assert current_user == ""
