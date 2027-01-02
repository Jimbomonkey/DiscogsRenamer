from PyQt6 import QtWidgets, QtSvgWidgets, QtCore, QtGui
from typing import Optional
from trackrenamer.core.constants import (
    APP_NAME,
    APP_VERSION,
    COMPANY_NAME,
    GITHUB_URL,
)
from trackrenamer.gui.utils import resource_path


class AboutDialog(QtWidgets.QDialog):

    def __init__(self, parent: Optional[QtWidgets.QWidget] = None) -> None:
        super().__init__(parent)

        self._init_ui()
        self.exec()

    def _init_ui(self) -> None:

        self.setWindowTitle(f"About {APP_NAME}")

        icon_label = QtWidgets.QLabel()
        icon_label.setPixmap(
            QtGui.QIcon(resource_path("trackrenamer/gui/icons/music_file.svg")).pixmap(
                64, 64
            )
        )

        text_label = QtWidgets.QLabel()
        text_label.setWordWrap(True)
        text_label.setFixedWidth(500)
        text_label.setOpenExternalLinks(True)
        text_label.setText(
            f"<b><font size=6>{APP_NAME}</font></b><br>"
            f"<br><b><i>{COMPANY_NAME}</i>"
            f"<br>Version {APP_VERSION}<br></b>"
            "<br>I welcome your feedback.  If you have any suggestions, notice a mistake, or experience any technical problems, please get in touch via this project's GitHub page"
            f"<br><a href='{GITHUB_URL}'>{GITHUB_URL}</a><br>"
            "<br>This application uses Discogs' API but is not affiliated with, sponsored or endorsed by Discogs. 'Discogs' is a trademark of Zink Media, LLC.<br>"
            f"<br>Copyright \u00a9 2025-2026 {COMPANY_NAME}<br>"
            "<br>Button icons courtesy of <a href='https://uxwing.com'>UXWing</a><br>"
            "<br>Licensed under the GNU General Public License, version 3 (GPLv3). "
            "You are free to use, modify, and redistribute this software "
            "under the terms of the GPLv3. "
            "This program is distributed WITHOUT ANY WARRANTY; "
            "without even the implied warranty of MERCHANTABILITY "
            "or FITNESS FOR A PARTICULAR PURPOSE<br>"
            "<br>For full license details, visit: "
            "<a href='https://www.gnu.org/licenses/gpl-3.0.html'>https://www.gnu.org/licenses/gpl-3.0.html</a><br>"
        )

        button = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok
        )
        button.accepted.connect(self.accept)

        gplv3_logo = QtSvgWidgets.QSvgWidget(
            resource_path("trackrenamer/gui/icons/gplv3_logo.svg")
        )
        gplv3_logo.setFixedSize(QtCore.QSize(180, 88))

        content_layout = QtWidgets.QVBoxLayout()
        content_layout.addWidget(text_label)
        content_layout.addWidget(
            gplv3_logo, alignment=QtCore.Qt.AlignmentFlag.AlignLeft
        )

        horiontal_layout = QtWidgets.QHBoxLayout()
        horiontal_layout.setSpacing(16)
        horiontal_layout.addWidget(icon_label, 0, QtCore.Qt.AlignmentFlag.AlignTop)
        horiontal_layout.addLayout(content_layout, 1)

        vertical_layout = QtWidgets.QVBoxLayout()
        vertical_layout.addLayout(horiontal_layout)
        vertical_layout.addWidget(button)

        self.setLayout(vertical_layout)
