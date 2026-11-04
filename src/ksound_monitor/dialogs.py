"""Configuration dialogs for KSound-Monitor."""

from typing import TYPE_CHECKING

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from .autostart import sync_autostart
from .config import Config, save_config
from .icons import resolve_icon

if TYPE_CHECKING:
    from .switcher import Sink


COMMON_ICONS: list[tuple[str, str]] = [
    ("audio-headphones", "Headphones"),
    ("audio-headphones-bluetooth", "Headphones (Bluetooth)"),
    ("audio-headset", "Headset"),
    ("audio-speakers", "Speakers"),
    ("audio-card", "Audio Card"),
    ("audio-volume-high", "Volume High"),
    ("audio-volume-medium", "Volume Medium"),
    ("audio-volume-low", "Volume Low"),
    ("video-display", "Display / HDMI"),
    ("video-television", "Television"),
    ("bluetooth-active", "Bluetooth Active"),
    ("network-wireless-bluetooth", "Bluetooth"),
    ("computer-laptop", "Laptop"),
    ("computer", "Computer"),
    ("multimedia-player", "Media Player"),
    ("preferences-desktop-multimedia", "Multimedia"),
]


class IconPickerDialog(QDialog):
    """Dialog for selecting a tray icon."""

    def __init__(self, current_icon: str | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle("Choose Tray Icon")
        self.resize(620, 480)

        layout = QVBoxLayout(self)

        intro = QLabel(
            "Pick one of the most common icon-theme choices, or type a custom icon name."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        self._search_edit = QLineEdit()
        self._search_edit.setPlaceholderText("Filter icons by name...")
        self._search_edit.textChanged.connect(self._apply_filter)
        layout.addWidget(self._search_edit)

        self._icon_list = QListWidget()
        self._icon_list.setViewMode(QListWidget.ViewMode.IconMode)
        self._icon_list.setIconSize(QSize(32, 32))
        self._icon_list.setResizeMode(QListWidget.ResizeMode.Adjust)
        self._icon_list.setMovement(QListWidget.Movement.Static)
        self._icon_list.setSpacing(10)
        self._icon_list.itemSelectionChanged.connect(self._sync_from_selection)
        self._icon_list.itemDoubleClicked.connect(lambda _: self.accept())
        layout.addWidget(self._icon_list, stretch=1)

        custom_layout = QHBoxLayout()
        custom_label = QLabel("Icon name")
        self._custom_name = QLineEdit(current_icon or "")
        self._custom_name.setPlaceholderText("audio-headphones")
        self._custom_name.textChanged.connect(self._update_preview)
        custom_layout.addWidget(custom_label)
        custom_layout.addWidget(self._custom_name, stretch=1)
        layout.addLayout(custom_layout)

        preview_layout = QHBoxLayout()
        preview_title = QLabel("Preview")
        self._preview = QLabel()
        self._preview.setFixedSize(40, 40)
        self._preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_name = QLabel()
        self._preview_name.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        preview_layout.addWidget(preview_title)
        preview_layout.addWidget(self._preview)
        preview_layout.addWidget(self._preview_name, stretch=1)
        layout.addLayout(preview_layout)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._populate_icons(current_icon)
        self._update_preview()

    def selected_icon_name(self) -> str:
        """Return the currently selected icon name."""
        return self._custom_name.text().strip()

    def _populate_icons(self, current_icon: str | None) -> None:
        current_item: QListWidgetItem | None = None
        for icon_name, label in COMMON_ICONS:
            item = QListWidgetItem(resolve_icon(icon_name), label)
            item.setData(Qt.ItemDataRole.UserRole, icon_name)
            item.setToolTip(icon_name)
            self._icon_list.addItem(item)
            if current_icon == icon_name:
                current_item = item

        if current_item is not None:
            self._icon_list.setCurrentItem(current_item)

    def _apply_filter(self, text: str) -> None:
        query = text.strip().lower()
        for index in range(self._icon_list.count()):
            item = self._icon_list.item(index)
            icon_name = str(item.data(Qt.ItemDataRole.UserRole))
            label = item.text().lower()
            hidden = (
                bool(query) and query not in icon_name.lower() and query not in label
            )
            item.setHidden(hidden)

    def _sync_from_selection(self) -> None:
        item = self._icon_list.currentItem()
        if item is None:
            return
        self._custom_name.setText(str(item.data(Qt.ItemDataRole.UserRole)))

    def _update_preview(self) -> None:
        icon_name = self.selected_icon_name()
        self._preview_name.setText(icon_name or "No icon selected")

        if not icon_name:
            self._preview.clear()
            return

        icon = resolve_icon(icon_name)
        if icon.isNull():
            self._preview.setText("?")
            return

        self._preview.setPixmap(icon.pixmap(32, 32))


class ConfigureDialog(QDialog):
    """Dialog for assigning exact icons to detected sinks."""

    def __init__(
        self,
        config: Config,
        sinks: list["Sink"],
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._config = config
        self._sinks = sinks
        self._selected_icons: dict[str, str | None] = {
            sink.name: config.device_icons.get(sink.name) for sink in sinks
        }
        self._rows: dict[str, dict[str, QWidget]] = {}

        self.setWindowTitle("Configure Audio Output Icons")
        self.resize(760, 520)

        layout = QVBoxLayout(self)

        intro = QLabel(
            "Choose exact tray icons for your currently detected audio outputs. Exact device choices override automatic regex matching."
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        self._autostart_checkbox = QCheckBox("Start automatically with KDE")
        self._autostart_checkbox.setChecked(config.autostart_enabled)
        layout.addWidget(self._autostart_checkbox)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        layout.addWidget(scroll_area, stretch=1)

        container = QWidget()
        grid = QGridLayout(container)
        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        grid.setColumnStretch(3, 1)

        if not sinks:
            grid.addWidget(QLabel("No audio outputs were detected."), 0, 0, 1, 4)
        else:
            for row_index, sink in enumerate(sinks):
                self._build_sink_row(grid, row_index, sink)

        scroll_area.setWidget(container)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _build_sink_row(self, grid: QGridLayout, row: int, sink: "Sink") -> None:
        device_label = QLabel(
            f"<b>{sink.display_name}</b><br><small>{sink.name}</small>"
        )
        device_label.setWordWrap(True)
        device_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        device_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )

        preview = QLabel()
        preview.setFixedSize(40, 40)
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)

        status = QLabel()
        status.setWordWrap(True)

        choose_button = QPushButton("Choose Icon...")
        choose_button.clicked.connect(
            lambda _checked=False, name=sink.name: self._pick_icon(name)
        )

        auto_button = QPushButton("Use Automatic")
        auto_button.clicked.connect(
            lambda _checked=False, name=sink.name: self._reset_icon(name)
        )

        button_box = QWidget()
        button_layout = QHBoxLayout(button_box)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.addWidget(choose_button)
        button_layout.addWidget(auto_button)

        grid.addWidget(device_label, row, 0)
        grid.addWidget(preview, row, 1)
        grid.addWidget(status, row, 2)
        grid.addWidget(button_box, row, 3)

        self._rows[sink.name] = {"preview": preview, "status": status}
        self._refresh_sink_row(sink)

    def _pick_icon(self, sink_name: str) -> None:
        dialog = IconPickerDialog(self._selected_icons.get(sink_name), self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        icon_name = dialog.selected_icon_name()
        if not icon_name:
            return

        self._selected_icons[sink_name] = icon_name
        sink = self._get_sink_by_name(sink_name)
        if sink is not None:
            self._refresh_sink_row(sink)

    def _reset_icon(self, sink_name: str) -> None:
        self._selected_icons[sink_name] = None
        sink = self._get_sink_by_name(sink_name)
        if sink is not None:
            self._refresh_sink_row(sink)

    def _refresh_sink_row(self, sink: "Sink") -> None:
        override_icon = self._selected_icons.get(sink.name)
        if override_icon:
            icon_name = override_icon
            status_text = f"Exact icon: <code>{override_icon}</code>"
        else:
            icon_name = self._config.get_automatic_icon_for_sink(sink.description)
            status_text = f"Automatic icon: <code>{icon_name}</code>"

        row = self._rows[sink.name]
        preview = row["preview"]
        status = row["status"]

        icon = resolve_icon(icon_name)
        if icon.isNull():
            preview.setText("?")
        else:
            preview.setPixmap(icon.pixmap(32, 32))

        status.setText(status_text)

    def _save_and_accept(self) -> None:
        for sink in self._sinks:
            self._config.set_device_icon(sink.name, self._selected_icons.get(sink.name))

        self._config.autostart_enabled = self._autostart_checkbox.isChecked()

        save_config(self._config)
        sync_autostart(self._config)
        self.accept()

    def _get_sink_by_name(self, sink_name: str):
        for sink in self._sinks:
            if sink.name == sink_name:
                return sink
        return None
