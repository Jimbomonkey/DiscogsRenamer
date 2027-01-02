import pytest
from unittest.mock import patch, MagicMock
from tests.helpers import make_mock_artist
from trackrenamer.core.discogs_manager import DiscogsManager
from trackrenamer.core.auth.auth_manager import AuthManager
from discogs_client import Release, Track, Artist
from discogs_client.exceptions import HTTPError
from trackrenamer.core.exceptions import (
    AuthenticationError,
    ReleaseNotFoundError,
    DiscogsUnavailableError,
)
from requests.exceptions import RequestException
from collections.abc import Iterator


@pytest.fixture
def mock_auth_manager() -> MagicMock:
    auth = MagicMock(spec_set=AuthManager)
    auth.get_token.return_value = "mock_token"
    return auth


@pytest.fixture
def discogs_manager(
    mock_auth_manager: MagicMock, mock_discogs_client: MagicMock
) -> Iterator[DiscogsManager]:
    with patch(
        "trackrenamer.core.discogs_manager.Client",
        return_value=mock_discogs_client,
    ):
        yield DiscogsManager(mock_auth_manager)


def test_get_release_success(
    discogs_manager: DiscogsManager,
    mock_discogs_client: MagicMock,
    mock_discogs_release: MagicMock,
) -> None:
    mock_discogs_client.release.return_value = mock_discogs_release
    release_id = 12345

    result = discogs_manager.get_release(release_id)

    mock_discogs_client.release.assert_called_once_with(release_id)
    assert result is mock_discogs_release


@pytest.mark.parametrize(
    ("error_code", "expected_exception"),
    [
        (401, AuthenticationError),
        (404, ReleaseNotFoundError),
        (500, DiscogsUnavailableError),
    ],
)
def test_get_release_raises_for_http_error(
    discogs_manager: DiscogsManager,
    mock_discogs_client: MagicMock,
    error_code: int,
    expected_exception: type[Exception],
) -> None:
    mock_discogs_client.release.side_effect = HTTPError("Test error", error_code)
    release_id = 54321

    with pytest.raises(expected_exception):
        discogs_manager.get_release(release_id)

    mock_discogs_client.release.assert_called_once_with(release_id)


def test_get_release_raises_when_discogs_unreachable(
    discogs_manager: DiscogsManager, mock_discogs_client: MagicMock
) -> None:
    mock_discogs_client.release.side_effect = RequestException("Test error")

    with pytest.raises(DiscogsUnavailableError):
        discogs_manager.get_release(54321)


def test_get_tracklist(mock_discogs_release: Release) -> None:
    discogs_manager = DiscogsManager()
    tracklist = discogs_manager.get_tracklist(mock_discogs_release)

    assert isinstance(tracklist, list)
    assert len(tracklist) == 3
    assert all(isinstance(track, Track) for track in tracklist)


def test_get_release_artists(
    mock_discogs_release: MagicMock, mock_discogs_artist: MagicMock
) -> None:
    discogs_manager = DiscogsManager()
    artists = discogs_manager.get_release_artists(mock_discogs_release)
    assert artists == [mock_discogs_artist]


def test_get_release_title(mock_discogs_release: Release) -> None:
    discogs_manager = DiscogsManager()
    title = discogs_manager.get_release_title(mock_discogs_release)
    assert title == "Mock & Test"


def test_get_release_url(mock_discogs_release: Release) -> None:
    discogs_manager = DiscogsManager()
    url = discogs_manager.get_release_url(mock_discogs_release)
    assert url == "https://test.release.url"


@pytest.mark.parametrize(
    ("mock_artists", "expected_artist_strings"),
    [
        ([("Test Artist", "")], "Test Artist"),
        ([("Test Artist (2)", "")], "Test Artist"),
        ([("Artist One", "&"), ("Artist Two", "")], "Artist One & Artist Two"),
        ([("Artist One", ","), ("Artist Two", "")], "Artist One, Artist Two"),
        (
            [("Artist One", ","), ("Artist Two", "&"), ("Artist Three", "")],
            "Artist One, Artist Two & Artist Three",
        ),
    ],
)
def test_format_artists(
    discogs_manager: DiscogsManager,
    mock_artists: list[tuple[str, str]],
    expected_artist_strings: str,
) -> None:
    mock_artists_list: list[Artist] = [
        make_mock_artist(name, join) for name, join in mock_artists
    ]

    assert discogs_manager.format_artists(mock_artists_list) == expected_artist_strings
