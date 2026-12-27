from unittest.mock import MagicMock
from discogs_client import Artist


def make_mock_artist(name: str, join: str) -> MagicMock:
    mock_artist = MagicMock(spec_set=Artist)
    mock_artist.name = name
    mock_artist.join = join
    return mock_artist
