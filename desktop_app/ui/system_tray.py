"""
System Tray
===========
Icon trên system tray (khay hệ thống).
Cho phép điều khiển ứng dụng từ tray:
- Bật/tắt dịch
- Mở settings
- Mở lịch sử
- Thoát ứng dụng
"""

import sys
import os

from PyQt6.QtWidgets import (
    QSystemTrayIcon, QMenu, QApplication
)
from PyQt6.QtCore import pyqtSignal, QObject
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.config import Config


class SystemTray(QObject):
    """
    System tray icon với context menu.
    
    Signals:
        toggle_requested: Bật/tắt dịch
        settings_requested: Mở settings
        history_requested: Mở lịch sử
        quit_requested: Thoát ứng dụng
    """
    
    toggle_requested = pyqtSignal(bool)  # (is_enabled)
    settings_requested = pyqtSignal()
    history_requested = pyqtSignal()
    quit_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._config = Config()
        self._is_enabled = True
        
        self._setup_tray()
        self._setup_menu()
    
    def _create_default_icon(self) -> QIcon:
        """Tạo icon mặc định (chữ T trong hình tròn)."""
        size = 64
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor(0, 0, 0, 0))  # Transparent
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Vẽ hình tròn nền
        painter.setBrush(QColor("#4CAF50"))  # Green
        painter.setPen(QColor("#4CAF50"))
        painter.drawEllipse(4, 4, size - 8, size - 8)
        
        # Vẽ chữ T
        painter.setPen(QColor("#FFFFFF"))
        font = painter.font()
        font.setPointSize(28)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), 0x0084, "T")  # AlignCenter
        
        painter.end()
        
        return QIcon(pixmap)
    
    def _create_disabled_icon(self) -> QIcon:
        """Tạo icon khi disabled (màu xám)."""
        size = 64
        pixmap = QPixmap(size, size)
        pixmap.fill(QColor(0, 0, 0, 0))
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Vẽ hình tròn nền xám
        painter.setBrush(QColor("#666666"))
        painter.setPen(QColor("#666666"))
        painter.drawEllipse(4, 4, size - 8, size - 8)
        
        # Vẽ chữ T
        painter.setPen(QColor("#FFFFFF"))
        font = painter.font()
        font.setPointSize(28)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), 0x0084, "T")
        
        painter.end()
        
        return QIcon(pixmap)
    
    def _setup_tray(self) -> None:
        """Thiết lập system tray icon."""
        self._tray = QSystemTrayIcon(self._create_default_icon())
        self._tray.setToolTip("Translate Immediately")
        
        # Double click để toggle
        self._tray.activated.connect(self._on_tray_activated)
    
    def _setup_menu(self) -> None:
        """Thiết lập context menu."""
        self._menu = QMenu()
        
        # Toggle action
        self._toggle_action = QAction("🔵 Đang bật", self._menu)
        self._toggle_action.triggered.connect(self._on_toggle)
        self._menu.addAction(self._toggle_action)
        
        self._menu.addSeparator()
        
        # History action
        history_action = QAction("📚 Lịch sử tra từ", self._menu)
        history_action.triggered.connect(lambda: self.history_requested.emit())
        self._menu.addAction(history_action)
        
        # Settings action
        settings_action = QAction("⚙️ Cài đặt", self._menu)
        settings_action.triggered.connect(lambda: self.settings_requested.emit())
        self._menu.addAction(settings_action)
        
        self._menu.addSeparator()
        
        # About action
        about_action = QAction("ℹ️ Về ứng dụng", self._menu)
        about_action.triggered.connect(self._show_about)
        self._menu.addAction(about_action)
        
        self._menu.addSeparator()
        
        # Quit action
        quit_action = QAction("❌ Thoát", self._menu)
        quit_action.triggered.connect(lambda: self.quit_requested.emit())
        self._menu.addAction(quit_action)
        
        self._tray.setContextMenu(self._menu)
    
    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        """Handle double click trên tray icon."""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._on_toggle()
    
    def _on_toggle(self) -> None:
        """Toggle bật/tắt dịch."""
        self._is_enabled = not self._is_enabled
        self._update_state()
        self.toggle_requested.emit(self._is_enabled)
    
    def _update_state(self) -> None:
        """Cập nhật icon và menu theo trạng thái."""
        if self._is_enabled:
            self._tray.setIcon(self._create_default_icon())
            self._toggle_action.setText("🔵 Đang bật")
            self._tray.setToolTip("Translate Immediately - Đang bật")
        else:
            self._tray.setIcon(self._create_disabled_icon())
            self._toggle_action.setText("⚫ Đang tắt")
            self._tray.setToolTip("Translate Immediately - Đang tắt")
    
    def _show_about(self) -> None:
        """Hiển thị thông tin về ứng dụng."""
        self._tray.showMessage(
            "Translate Immediately",
            "Ứng dụng dịch nhanh v1.0\n"
            "Nhấn Ctrl+Alt và rê chuột vào từ để dịch.\n\n"
            "© 2024",
            QSystemTrayIcon.MessageIcon.Information,
            3000
        )
    
    def show(self) -> None:
        """Hiển thị tray icon."""
        self._tray.show()
    
    def hide(self) -> None:
        """Ẩn tray icon."""
        self._tray.hide()
    
    def is_enabled(self) -> bool:
        """Kiểm tra trạng thái bật/tắt."""
        return self._is_enabled
    
    def set_enabled(self, enabled: bool) -> None:
        """Đặt trạng thái bật/tắt."""
        self._is_enabled = enabled
        self._update_state()
    
    def show_message(self, title: str, message: str, 
                     icon: QSystemTrayIcon.MessageIcon = QSystemTrayIcon.MessageIcon.Information,
                     duration: int = 3000) -> None:
        """Hiển thị notification từ tray."""
        self._tray.showMessage(title, message, icon, duration)


# Test standalone
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    tray = SystemTray()
    tray.show()
    
    # Kết nối signals để test
    tray.toggle_requested.connect(lambda e: print(f"Toggle: {e}"))
    tray.quit_requested.connect(app.quit)
    
    sys.exit(app.exec())
