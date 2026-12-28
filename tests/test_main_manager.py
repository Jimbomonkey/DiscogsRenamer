# pyright: reportPrivateUsage=false

from PyQt6 import QtWidgets
from pathlib import Path
from pytestqt.qtbot import QtBot
from pytest import MonkeyPatch, fixture, mark
from unittest.mock import patch, MagicMock
from collections.abc import Iterator
from discogs_client.exceptions import HTTPError

from discogsrenamer.core.main_manager import MainManager
from discogsrenamer.core.discogs_manager import DiscogsManager
from discogsrenamer.core.models.release_data import ReleaseData
from discogsrenamer.core.models.track_data import TrackData
from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.core.auth.auth_data_class import AuthenticationResult, AuthStatus
from discogsrenamer.gui.widgets.tracklist import Tracklist
from discogsrenamer.gui.widgets.list_item_widget import ListItemWidget

from collections import deque


@fixture
def mock_auth_manager() -> MagicMock:
    auth = MagicMock(spec_set=AuthManager)
    auth.get_token.return_value = "mock_token"
    return auth


@fixture
def discogs_manager(
    mock_auth_manager: MagicMock, mock_discogs_client: MagicMock
) -> Iterator[DiscogsManager]:
    with patch(
        "discogsrenamer.core.discogs_manager.Client",
        return_value=mock_discogs_client,
    ):
        yield DiscogsManager(mock_auth_manager)


@fixture(autouse=True)
def authenticated() -> Iterator[None]:
    result = AuthenticationResult(AuthStatus.AUTHENTICATED, "test_user", "Signed in")
    with (
        patch.object(AuthManager, "verify_saved_token", return_value=result),
        patch.object(AuthManager, "get_token", return_value="mock_token"),
    ):
        yield


@fixture
def main_manager_with_folder_path(qtbot: QtBot, tmp_path: Path) -> MainManager:
    main_manager = MainManager()
    main_manager._ui.set_folder_path_label(str(tmp_path))
    return main_manager


@fixture
def file_renaming_info() -> list[tuple[str, Path, Path]]:
    return [
        ("1", Path("1 - firsttrack.mp3"), Path("1 - First.mp3")),
        ("2", Path("2 - secondtrack.mp3"), Path("2 - Second.mp3")),
        ("3", Path("3 - thirdtrack.mp3"), Path("3 - Third.mp3")),
    ]


def test_list_audio_files_in_folder(qtbot: QtBot, tmp_path: Path) -> None:
    main_manager = MainManager()

    test_filenames = ["track_1.mp3", "track_2.MP3", "README", "text_file.txt"]

    for filename in test_filenames:
        (tmp_path / filename).touch()

    audio_file_list = main_manager._list_audio_files_in_folder(tmp_path)

    assert [item.original_filename for item in audio_file_list] == [
        "track_1.mp3",
        "track_2.MP3",
    ]


def test_rename_files(
    monkeypatch: MonkeyPatch,
    tmp_path: Path,
    main_manager_with_folder_path: MainManager,
    file_renaming_info: list[tuple[str, Path, Path]],
) -> None:

    # Create dummy QMessageBox which simulates an OK click
    def dummy_qmessagebox(
        *args: object, **kwargs: object
    ) -> QtWidgets.QMessageBox.StandardButton:
        return QtWidgets.QMessageBox.StandardButton.Ok

    monkeypatch.setattr(QtWidgets.QMessageBox, "information", dummy_qmessagebox)

    # Create dummy files in tmp_path
    for pair in file_renaming_info:
        (tmp_path / pair[1]).write_text("dummy content")

    main_manager_with_folder_path._rename_files(file_renaming_info)

    # Check files with new names exist
    # and files with old names no longer exist
    for info in file_renaming_info:
        assert (tmp_path / info[2]).exists()
        assert not (tmp_path / info[1]).exists()


@mark.parametrize(
    "exception_type, expected_snippet",
    [
        (FileNotFoundError, "not be found"),
        (PermissionError, "permission denied"),
        (FileExistsError, "already exists"),
    ],
    ids=[
        "File not found",
        "Permission error",
        "File already exists",
    ],
)
@patch("discogsrenamer.core.main_manager.QtWidgets.QMessageBox.critical")
def test_all_rename_errors(
    mock_critical_messagebox: QtWidgets.QMessageBox,
    qtbot: QtBot,
    tmp_path: Path,
    main_manager_with_folder_path: MainManager,
    file_renaming_info: list[tuple[str, Path, Path]],
    exception_type: type[OSError],
    expected_snippet: str,
):
    with patch("os.rename", side_effect=exception_type):

        # Create dummy files in tmp_path
        for pair in file_renaming_info:
            (tmp_path / pair[1]).write_text("dummy content")

        main_manager_with_folder_path._rename_files(file_renaming_info)

        # Check critical messagebox was called and
        # it contains the expected snippet of text
        assert mock_critical_messagebox.called
        args, _ = mock_critical_messagebox.call_args
        assert expected_snippet in args[2].lower()


@fixture
def release_data() -> ReleaseData:
    return ReleaseData(
        release_artists='A Tribe Called Test<>:"/\\|?*',
        release_title='Testify<>:"/\\|?*',
        sub_tracks=False,
    )


def test_sanitise_trackdata(qtbot: QtBot, release_data: ReleaseData) -> None:
    main_manager = MainManager()

    track_data = deque(
        [
            TrackData(
                release=release_data,
                track_position="1",
                track_artists='<>:"/\\|?*',
                track_title='<>:"/\\|?*',
            )
        ]
    )

    INVALID_CHARS_REPLACEMENTS: list[tuple[str, str]] = [
        ("<", "("),
        (">", ")"),
        (":", ""),
        ('"', ""),
        ("/", ","),
        ("\\", ","),
        ("|", ","),
        ("?", ""),
        ("*", ""),
    ]
    sanitised_track_data: deque[TrackData] = main_manager._sanitise_trackdata(
        track_data, INVALID_CHARS_REPLACEMENTS
    )

    assert isinstance(sanitised_track_data, deque)
    assert all(isinstance(item, TrackData) for item in sanitised_track_data)

    expected = "(),,,"

    sanitised_track = sanitised_track_data.pop()

    assert sanitised_track.release.release_artists == "A Tribe Called Test(),,,"
    assert sanitised_track.release.release_title == "Testify(),,,"
    assert sanitised_track.track_artists == expected
    assert sanitised_track.track_title == expected


@mark.parametrize(
    ("error_code", "expected_label"),
    [
        (401, "Discogs rejected your token"),
        (
            404,
            "Failed to fetch release 54321 \n Check the code is correct",
        ),
        (
            500,
            "Discogs couldn't be reached or returned an error \n Try again in a moment",
        ),
    ],
    ids=[
        "Authentication error",
        "Release not found",
        "Discogs unavailable",
    ],
)
def test_load_release_errors_update_tracklist_label(
    qtbot: QtBot,
    discogs_manager: DiscogsManager,
    mock_auth_manager: MagicMock,
    mock_discogs_client: MagicMock,
    error_code: int,
    expected_label: str,
) -> None:

    main_manager = MainManager()
    main_manager._auth_manager = mock_auth_manager
    main_manager._discogs_manager = discogs_manager

    mock_discogs_client.release.side_effect = HTTPError("Test error", error_code)
    main_manager._ui.release_lineedit.setText("54321")

    main_manager._load_release()
    mock_discogs_client.release.assert_called_once()

    assert main_manager._ui.release_listwidget._tracklist_label.text() == expected_label


def test_load_release_success_populates_release_widgets(
    qtbot: QtBot,
    discogs_manager: DiscogsManager,
    mock_auth_manager: MagicMock,
    mock_discogs_client: MagicMock,
    mock_discogs_release: MagicMock,
) -> None:
    main_manager = MainManager()
    main_manager._auth_manager = mock_auth_manager
    main_manager._discogs_manager = discogs_manager
    mock_discogs_client.release.return_value = mock_discogs_release

    main_manager._ui.release_lineedit.setText("54321")

    main_manager._load_release()
    mock_discogs_client.release.assert_called_once()

    tracklist: Tracklist = main_manager._ui.release_listwidget
    rows: list[tuple[str, str]] = []

    for row in range(tracklist.count()):
        widget = tracklist.itemWidget(tracklist.item(row))
        assert isinstance(widget, ListItemWidget)
        rows.append((widget.get_track_number(), widget.get_original_filename()))

    assert rows == [
        ("1", "DJ Mock - Track One"),
        ("2", "DJ Mock - Track Two"),
        ("3", "DJ Mock - Track Three"),
    ]
