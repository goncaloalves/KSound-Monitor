"""Icon resolution and custom composite icon generation."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


BLUETOOTH_HEADPHONES_ICON = "audio-headphones-bluetooth"


def resolve_icon(icon_name: str, fallback_icon: str | None = None) -> QIcon:
    """Resolve an icon by name, supporting custom composite icons.

    Args:
        icon_name: The icon name (e.g. 'audio-headphones-bluetooth' or theme icon).
        fallback_icon: Optional fallback icon name if the requested one is missing.

    Returns:
        A QIcon ready for the system tray or dialog preview.
    """
    if icon_name == BLUETOOTH_HEADPHONES_ICON:
        icon = _build_headphones_bluetooth_icon()
        if not icon.isNull():
            return icon

    icon = QIcon.fromTheme(icon_name)
    if icon.isNull() and fallback_icon:
        icon = QIcon.fromTheme(fallback_icon)
    if icon.isNull():
        icon = QIcon.fromTheme("audio-volume-medium")
    return icon


def _build_headphones_bluetooth_icon() -> QIcon:
    """Create a headphones icon with a crisp Bluetooth badge in the bottom-right corner."""
    base_icon = QIcon.fromTheme("audio-headphones")
    if base_icon.isNull():
        return base_icon

    composite = QIcon()
    for size in (16, 22, 24, 32, 48, 64):
        canvas = QPixmap(size, size)
        canvas.fill(Qt.GlobalColor.transparent)

        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # Draw base headphones icon
        base_pixmap = base_icon.pixmap(size, size)
        painter.drawPixmap(0, 0, base_pixmap)

        # Badge dimensions in the bottom-right corner
        badge_r = size * 0.25
        cx = size - badge_r - (size * 0.03)
        cy = size - badge_r - (size * 0.03)

        # Clear a slightly larger halo around the badge so it separates cleanly from the earcup
        halo_r = badge_r + max(1.0, size * 0.04)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
        painter.setBrush(Qt.GlobalColor.transparent)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), halo_r, halo_r)

        # Draw Bluetooth blue circular badge
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        painter.setBrush(QColor("#1d99f3"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), badge_r, badge_r)

        # Draw crisp white Bluetooth rune inside the badge
        s = badge_r * 0.65
        rune = QPainterPath()
        # Vertical spine and two right triangles of Bluetooth symbol
        rune.moveTo(cx - s * 0.45, cy - s * 0.48)
        rune.lineTo(cx + s * 0.45, cy + s * 0.45)
        rune.lineTo(cx - s * 0.05, cy + s * 0.92)
        rune.lineTo(cx - s * 0.05, cy - s * 0.92)
        rune.lineTo(cx + s * 0.45, cy - s * 0.45)
        rune.lineTo(cx - s * 0.45, cy + s * 0.48)

        pen = QPen(QColor("#ffffff"))
        pen.setWidthF(max(1.2, size * 0.055))
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(rune)

        painter.end()
        composite.addPixmap(canvas)

    return composite
