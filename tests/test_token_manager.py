import keyring
import pytest
import requests
from unittest.mock import patch
from collections.abc import Iterator

from keyring.errors import PasswordDeleteError

from discogsrenamer.core.constants import APP_NAME, TOKEN_KEY
from discogsrenamer.core.auth.token_manager import TokenManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus
from discogs_client.exceptions import HTTPError


@pytest.fixture
def token_manager() -> TokenManager:
    return TokenManager()


def _delete_test_token(app_name: str) -> None:
    try:
        keyring.delete_password(app_name, TOKEN_KEY)
    except PasswordDeleteError:
        pass


# Change the app name for the tests to avoid deleting my saved token
@pytest.fixture
def set_test_token_for_load(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    test_app_name = f"{APP_NAME}-test"
    monkeypatch.setattr(
        "discogsrenamer.core.auth.token_manager.APP_NAME", test_app_name
    )

    test_token = "test_token_abc_123"
    keyring.set_password(test_app_name, TOKEN_KEY, test_token)
    yield test_token
    _delete_test_token(test_app_name)


def test_load_token_returns_correct_value(
    token_manager: TokenManager, set_test_token_for_load: str
) -> None:
    assert token_manager.load_token() == set_test_token_for_load


def test_load_token_returns_none_if_missing(token_manager: TokenManager) -> None:
    test_app_name = f"{APP_NAME}-test"
    _delete_test_token(test_app_name)
    assert token_manager.load_token() is None


@pytest.fixture
def set_test_token_for_save() -> Iterator[str]:
    test_token = "test_token_abc_123"
    yield test_token  # Pass token to the test
    _delete_test_token()


def test_save_token_stores_value(
    token_manager: TokenManager, set_test_token_for_save: str
):
    token_manager.save_token(set_test_token_for_save)
    assert set_test_token_for_save == keyring.get_password(APP_NAME, TOKEN_KEY)


@pytest.mark.parametrize(
    "token_input, side_effect, expected_response, expected_message",
    [
        (
            "valid_token",
            None,
            AuthStatus.AUTHENTICATED,
            "Authenticated as test_user",
        ),
        (
            "invalid_token",
            HTTPError(
                "401: Invalid consumer token. Please register an app before making requests.",
                401,
            ),
            AuthStatus.REJECTED,
            "Token verification failed",
        ),
        (
            "valid_token",
            HTTPError("Server error", 500),
            AuthStatus.UNREACHABLE,
            "Discogs couldn't check your token (Error code 500). Try again later",
        ),
        (
            "valid_token",
            requests.ConnectionError(),
            AuthStatus.UNREACHABLE,
            "Discogs unreachable. Check your connection",
        ),
        ("", None, AuthStatus.UNAUTHENTICATED, "No token provided"),
    ],
    ids=["valid", "rejected", "server_error", "offline", "empty"],
)
def test_verify_token(
    token_input: str,
    side_effect: Exception | None,
    expected_response: AuthStatus,
    expected_message: str,
):

    with patch("discogs_client.Client") as mock_client_class:
        identity = mock_client_class.return_value.identity
        identity.return_value.username = "test_user"
        identity.side_effect = side_effect

        token_manager = TokenManager()
        auth_result: AuthenticationResult = token_manager.verify_token(token_input)
        assert auth_result.status is expected_response
        assert auth_result.message == expected_message
