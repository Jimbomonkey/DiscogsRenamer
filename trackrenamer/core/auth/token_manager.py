import keyring
import discogs_client
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus
import requests
from discogs_client.exceptions import DiscogsAPIError, HTTPError

from discogsrenamer.core.constants import APP_NAME, APP_VERSION, TOKEN_KEY


class TokenManager:
    # Fetch the token from the keyring
    def load_token(self) -> str | None:
        return keyring.get_password(APP_NAME, TOKEN_KEY)

    # Save the token to the keyring
    def save_token(self, token: str) -> None:
        keyring.set_password(APP_NAME, TOKEN_KEY, token)

    # Verify a token by checking if it authenticates
    # Return a message to display on the token entry dialog
    def verify_token(self, token: str | None) -> AuthenticationResult:
        if not token:
            return AuthenticationResult(
                AuthStatus.UNAUTHENTICATED, None, "No token provided"
            )

        try:
            client = discogs_client.Client(
                f"{APP_NAME}/{APP_VERSION}", user_token=token
            )
            user = client.identity()
            username = str(user.username)
        # HTTPError is a kind of DiscogsAPIError, so it has to be caught first
        except HTTPError as error:
            status_code: int = error.status_code
            if status_code == 401:
                return AuthenticationResult(
                    AuthStatus.REJECTED, None, "Token verification failed"
                )

            return AuthenticationResult(
                AuthStatus.UNREACHABLE,
                None,
                f"Discogs couldn't check your token (Error code {status_code}). Try again later",
            )

        except (DiscogsAPIError, requests.RequestException):
            return AuthenticationResult(
                AuthStatus.UNREACHABLE,
                None,
                "Discogs unreachable. Check your connection",
            )

        return AuthenticationResult(
            AuthStatus.AUTHENTICATED, username, f"Authenticated as {username}"
        )
