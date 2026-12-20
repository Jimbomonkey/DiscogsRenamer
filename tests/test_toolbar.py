from PyQt6 import QtGui, QtCore

from pytestqt.qtbot import QtBot

from discogsrenamer.gui.toolbar import Toolbar
from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.gui.utils import resource_path

import pytest


@pytest.fixture
def auth_manager() -> AuthManager:
    return AuthManager()


def test_set_user_authenticated_icon(qtbot: QtBot, auth_manager: AuthManager) -> None:
    toolbar = Toolbar(auth_manager)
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
    test_user = "Test User"

    current_icon = toolbar.authentication_action.icon().pixmap(ICON_SIZE).toImage()
    current_user = toolbar.user_name.text()

    # Initially, there should be no authenticated user
    assert current_icon == unauthenticated_icon
    assert current_user == ""

    toolbar.set_user_authenticated_icon(test_user)
    current_icon = toolbar.authentication_action.icon().pixmap(ICON_SIZE).toImage()
    current_user = toolbar.user_name.text()

    # After setting a user, the authenticated icon should be set
    assert current_icon == authenticated_icon
    assert current_user == test_user
