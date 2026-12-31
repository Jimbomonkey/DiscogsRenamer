from unittest.mock import MagicMock
from discogs_client import Artist, Track


def make_mock_artist(name: str, join: str) -> MagicMock:
    mock_artist = MagicMock(spec_set=Artist)
    mock_artist.name = name
    mock_artist.join = join
    return mock_artist


# Not using MagicMock for Track as done with Artist,
# as MagicMock(spec_set=Track) has no `data` attribute.
# Track sets `data` in __init__, so it isn't on the class
# for the mock to copy.
def make_track(
    position: str,
    title: str,
    duration: str = "3:00",
    sub_tracks: list[dict[str, object]] | None = None,
) -> Track:
    data: dict[str, object] = {
        "position": position,
        "title": title,
        "duration": duration,
    }
    if sub_tracks is not None:
        data["sub_tracks"] = sub_tracks
    return Track(MagicMock(), data)
