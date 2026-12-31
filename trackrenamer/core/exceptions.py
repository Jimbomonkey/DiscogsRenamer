class AuthenticationError(Exception):
    """Discogs rejected the token."""


class ReleaseNotFoundError(Exception):
    """No release exists with that ID."""


class DiscogsUnavailableError(Exception):
    """Discogs couldn't be reached or returned an error."""
