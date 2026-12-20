from PyQt6 import QtWidgets, QtGui, QtCore
from typing import Optional
from pathlib import Path

from discogsrenamer.gui.toolbar import Toolbar
from discogsrenamer.gui.widgets.tracklist import Tracklist
from discogsrenamer.core.auth.auth_manager import AuthManager
from discogsrenamer.gui.widgets.action_button import ActionButton
from discogsrenamer.core.settings_protocol import SettingsProtocol

from discogsrenamer.core.constants import APP_NAME
from discogsrenamer.gui.utils import resource_path


class MainWindow(QtWidgets.QMainWindow):
    def __init__(
        self,
        auth_manager: AuthManager,
        settings: SettingsProtocol,
        parent: Optional[QtWidgets.QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self._auth_manager = auth_manager
        self._settings = settings
        self._init_ui()

    def _init_ui(self) -> None:

        self.ticked_release_tracks = 0
        self.ticked_folder_tracks = 0

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/disc.svg"))
        )
        self.toolbar = Toolbar(self._auth_manager)

        heading_font = QtGui.QFont()
        heading_font.setPointSize(16)
        heading_font.setBold(True)

        display_font = QtGui.QFont()
        display_font.setPointSize(12)

        release_label = QtWidgets.QLabel("Discogs Release")
        folder_label = QtWidgets.QLabel("Local Folder")

        release_label.setFont(heading_font)
        folder_label.setFont(heading_font)

        # Only allow release to be specified in form [r12345], r12345, or 12345
        regex = QtCore.QRegularExpression(r"(?:^[1-9]\d*$|^r[1-9]\d*$|^\[r[1-9]\d*\]$)")

        validator = QtGui.QRegularExpressionValidator(regex, self)

        release_number_label = QtWidgets.QLabel("Discogs Release Number")
        self.load_release_button = QtWidgets.QPushButton("Load Release")
        self.load_release_button.setToolTip("Load release data from Discogs")
        self.load_release_button.setEnabled(False)
        self.release_lineedit = QtWidgets.QLineEdit()

        self.clear_action = QtGui.QAction(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/clear.svg")),
            "Clear",
            self,
        )
        self.clear_action.triggered.connect(self.clear_release_lineedit)
        self.clear_action.setToolTip("Clear this field")

        self.release_lineedit.addAction(
            self.clear_action, QtWidgets.QLineEdit.ActionPosition.TrailingPosition
        )
        # Action must be set invisible after being added
        # to the lineedit otherwise it becomes visible again
        self.clear_action.setVisible(False)

        self.release_lineedit.setPlaceholderText(
            "Enter the Discogs release number you wish to load eg [r180865] or 180865"
        )
        self.release_lineedit.setValidator(validator)

        self.release_lineedit.textChanged.connect(self.load_release_button_enabled)

        self.release_artist_title_label = QtWidgets.QLabel()
        self.release_artist_title_label.setFont(display_font)

        self.file_browser_button = QtWidgets.QPushButton("Browse")
        self.file_browser_button.setToolTip("Browse music folders on this computer")
        self.folder_entry_label = QtWidgets.QLabel()
        self.folder_name_label = QtWidgets.QLabel()
        self.folder_name_label.setFont(display_font)

        release_entry_layout = QtWidgets.QHBoxLayout()
        release_entry_layout.addWidget(release_number_label)
        release_entry_layout.addWidget(self.release_lineedit)
        release_entry_layout.addWidget(self.load_release_button)
        # Ensure the label expands horizontally
        self.folder_entry_label.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Preferred,
        )

        self.transfer_button = QtWidgets.QPushButton(">>>>")
        self.transfer_button.setToolTip(
            "Set new filenames using the loaded Discogs data"
        )
        self.transfer_button.setEnabled(False)

        self.apply_button = QtWidgets.QPushButton("Apply")
        self.apply_button.setToolTip("Rename the files using the new filenames")
        self.apply_button.setEnabled(False)

        self.tick_count = QtWidgets.QLabel()
        self.tick_count.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        middle_layout = QtWidgets.QVBoxLayout()
        middle_layout.addStretch(1)
        middle_layout.addWidget(self.transfer_button)
        middle_layout.addWidget(self.tick_count)
        middle_layout.addWidget(self.apply_button)
        middle_layout.addStretch(1)

        folder_entry_layout = QtWidgets.QHBoxLayout()
        folder_entry_layout.addWidget(self.file_browser_button)
        folder_entry_layout.addWidget(self.folder_entry_label)

        self.release_listwidget = Tracklist(editable=False, settings=self._settings)
        self.folder_listwidget = Tracklist(editable=True, settings=self._settings)

        release_layout = QtWidgets.QVBoxLayout()
        release_layout.addWidget(release_label)
        release_layout.addLayout(release_entry_layout)
        release_layout.addWidget(self.release_artist_title_label)
        release_layout.addWidget(self.release_listwidget)

        # Create action buttons for Settings and About
        self.settings_action = QtGui.QAction(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/settings.svg")),
            "Settings",
            self,
        )
        self.settings_button = ActionButton(self.settings_action)

        self.about_action = QtGui.QAction(
            QtGui.QIcon(resource_path("discogsrenamer/gui/icons/about.svg")),
            "About",
            self,
        )
        self.about_button = ActionButton(self.about_action)

        folder_layout = QtWidgets.QVBoxLayout()
        folder_layout.addWidget(folder_label)
        folder_layout.addLayout(folder_entry_layout)
        folder_layout.addWidget(self.folder_name_label)

        toolbar_button_layout = QtWidgets.QHBoxLayout()
        toolbar_button_layout.addWidget(self.settings_button)
        toolbar_button_layout.addWidget(self.about_button)
        toolbar_button_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)

        folder_toolbar_layout = QtWidgets.QHBoxLayout()
        folder_toolbar_layout.addLayout(folder_layout)
        folder_toolbar_layout.addLayout(toolbar_button_layout)

        folder_layout = QtWidgets.QVBoxLayout()
        folder_layout.addLayout(folder_toolbar_layout)
        folder_layout.addWidget(self.folder_listwidget)

        listwidget_layout = QtWidgets.QHBoxLayout()
        listwidget_layout.addLayout(release_layout)
        listwidget_layout.addLayout(middle_layout)
        listwidget_layout.addLayout(folder_layout)

        vertical_layout = QtWidgets.QVBoxLayout()
        vertical_layout.addWidget(self.toolbar)
        vertical_layout.addLayout(listwidget_layout)

        # Set the listwidget layout as the layout for the window
        central_widget = QtWidgets.QWidget(self)
        central_widget.setLayout(vertical_layout)
        self.setCentralWidget(central_widget)

        self.showMaximized()

    def clear_release_lineedit(self) -> None:
        self.release_lineedit.clear()

    # Enable the load release button only if
    # there is valid text in the line edit
    def load_release_button_enabled(self) -> None:
        if self.release_lineedit.text() and self.release_lineedit.hasAcceptableInput():
            enabled = True
        else:
            enabled = False
        self.load_release_button.setEnabled(enabled)
        self.clear_action.setVisible(enabled)

    def apply_button_enabled(self, enabled: bool) -> None:
        self.apply_button.setEnabled(enabled)

    def handle_tick_count(self, tick_count: int, release_tracklist: bool) -> None:
        if release_tracklist:
            self.ticked_release_tracks = tick_count
        else:
            self.ticked_folder_tracks = tick_count

        self.update_tick_count_label()
        self.compare_counts()

    def update_tick_count_label(self) -> None:
        self.tick_count.setText(
            f"{self.ticked_release_tracks} vs {self.ticked_folder_tracks} \n selected"
        )

    def compare_counts(self) -> None:
        if self.ticked_release_tracks == self.ticked_folder_tracks and (
            self.ticked_release_tracks != 0 or self.ticked_folder_tracks != 0
        ):
            self.transfer_button.setEnabled(True)
        else:
            self.transfer_button.setEnabled(False)

    def update_release_artist_title_label(self, artist: str, title: str) -> None:
        self.release_artist_title_label.setText(f"{artist} - {title}")

    def update_folder_name_label(self, folder_name: str) -> None:
        self.folder_name_label.setText(folder_name)

    def set_folder_path_label(self, folder_path: str) -> None:
        self.folder_entry_label.setText(folder_path)

    def get_folder_path(self) -> Path | None:
        folder_path = self.folder_entry_label.text()
        return Path(folder_path) if folder_path.strip() else None
