# pyright: reportPrivateUsage=false

from pytest import fixture, mark
from unittest.mock import MagicMock

from discogsrenamer.core.auth.token_manager import TokenManager
from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus


@fixture
def mock_token_manager() -> MagicMock:
    return MagicMock(spec_set=TokenManager)


@mark.parametrize(
    ("auth_status", "expected_state"),
    [
        (AuthStatus.AUTHENTICATED, True),
        (AuthStatus.UNREACHABLE, True),
        (AuthStatus.UNAUTHENTICATED, False),
        (AuthStatus.REJECTED, False),
    ],
)
def test_is_authenticated(
    mock_token_manager: MagicMock, auth_status: AuthStatus, expected_state: bool
) -> None:
    auth_manager = AuthManager(mock_token_manager)
    authentication_result = AuthenticationResult(
        status=auth_status, username=None, message=""
    )
    auth_manager._set_result(authentication_result)

    assert auth_manager.is_authenticated is expected_state


def test_verify_saved_token_without_token(mock_token_manager: MagicMock) -> None:
    mock_token_manager.load_token.return_value = None

    result = AuthManager(mock_token_manager).verify_saved_token()

    assert result.status is AuthStatus.UNAUTHENTICATED
    mock_token_manager.verify_token.assert_not_called()


def test_verify_saved_token_with_token(mock_token_manager: MagicMock) -> None:
    expected = AuthenticationResult(
        AuthStatus.AUTHENTICATED, "test_user", "Authenticated as test_user"
    )
    mock_token_manager.load_token.return_value = "mock_token"
    mock_token_manager.verify_token.return_value = expected

    result = AuthManager(mock_token_manager).verify_saved_token()

    assert result is expected
    mock_token_manager.verify_token.assert_called_once_with("mock_token")


def test_invalidate(mock_token_manager: MagicMock) -> None:
    test_message = "test_message"
    test_auth_manager = AuthManager(mock_token_manager)

    received: list[AuthenticationResult] = []
    test_auth_manager.auth_changed.connect(received.append)

    test_auth_manager.invalidate(test_message)

    assert received == [
        AuthenticationResult(
            status=AuthStatus.REJECTED, username=None, message=test_message
        )
    ]
