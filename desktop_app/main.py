"""
Translate Immediately - Desktop Application
============================================
Entry point của ứng dụng.

Cách chạy:
    python main.py

Dependencies:
    pip install -r requirements.txt

Yêu cầu hệ thống (Linux):
    - xdotool: sudo apt install xdotool
    - xclip: sudo apt install xclip
"""

import sys
import os
import logging

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(__file__))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

from core.config import Config
from core.event_bus import EventBus
from core.logger import get_logger, log_exception, AppLogger
from services.hotkey_service import HotkeyService
from controllers.translation_controller import TranslationController
from ui.popup_window import PopupWindow
from ui.system_tray import SystemTray
from ui.settings_window import SettingsWindow
from ui.history_window import HistoryWindow


class Application:
    """
    Main Application class - Singleton.
    Quản lý lifecycle của toàn bộ ứng dụng.
    
    Responsibilities:
    - Khởi tạo Qt Application
    - Khởi tạo và kết nối các components
    - Xử lý app lifecycle (start, stop)
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Chỉ khởi tạo 1 lần
        if hasattr(self, '_initialized') and self._initialized:
            return
        
        # Logger đầu tiên
        self._logger = get_logger("Application")
        self._logger.info("=" * 50)
        self._logger.info("Translate Immediately v1.0 starting...")
        self._logger.info("=" * 50)
        
        self._config = Config()
        self._event_bus = EventBus()
        
        # Qt Application
        self._app = QApplication(sys.argv)
        self._app.setQuitOnLastWindowClosed(False)  # Không thoát khi đóng cửa sổ
        self._app.setApplicationName("Translate Immediately")
        self._app.setApplicationVersion("1.0.0")
        
        # Components
        self._logger.debug("Initializing components...")
        self._hotkey_service = HotkeyService()
        self._translation_controller = TranslationController()
        self._popup = PopupWindow()
        self._system_tray = SystemTray()
        
        # Windows (lazy init)
        self._settings_window = None
        self._history_window = None
        
        # Kết nối components
        self._setup_connections()
        
        self._initialized = True
        self._logger.info("Application initialized successfully")
        self._logger.info(f"Log file: {AppLogger.get_log_file_path()}")
    
    def _setup_connections(self) -> None:
        """Kết nối signals/slots giữa các components."""
        # Kết nối popup với controller
        self._translation_controller.set_popup(self._popup)
        
        # Kết nối hotkey service với controller
        self._hotkey_service.set_callback(self._on_hotkey_activated)
        
        # Kết nối system tray signals
        self._system_tray.toggle_requested.connect(self._on_toggle)
        self._system_tray.settings_requested.connect(self._on_settings)
        self._system_tray.history_requested.connect(self._on_history)
        self._system_tray.quit_requested.connect(self._on_quit)
    
    def _on_hotkey_activated(self) -> None:
        """Handler khi hotkey được kích hoạt."""
        # Delay nhỏ để đảm bảo selection được cập nhật
        QTimer.singleShot(50, self._translation_controller._on_hotkey_pressed)
    
    def _on_toggle(self, is_enabled: bool) -> None:
        """Handler khi toggle bật/tắt từ tray."""
        self._translation_controller.set_enabled(is_enabled)
        self._logger.info(f"Translation {'enabled' if is_enabled else 'disabled'} via tray")
        
        status = "bật" if is_enabled else "tắt"
        self._system_tray.show_message(
            "Translate Immediately",
            f"Đã {status} tính năng dịch nhanh"
        )
    
    def _on_settings(self) -> None:
        """Handler khi mở settings."""
        self._logger.debug("Settings window opened")
        
        # Tạo window nếu chưa có
        if self._settings_window is None:
            self._settings_window = SettingsWindow()
            self._settings_window.settings_changed.connect(self._on_settings_changed)
        
        self._settings_window.show()
        self._settings_window.raise_()
        self._settings_window.activateWindow()
    
    def _on_settings_changed(self) -> None:
        """Handler khi settings thay đổi."""
        self._logger.info("Settings changed, some changes require restart")
        # Có thể reload popup style ở đây nếu cần
    
    def _on_history(self) -> None:
        """Handler khi mở lịch sử."""
        self._logger.debug("History window opened")
        
        # Tạo window nếu chưa có
        if self._history_window is None:
            self._history_window = HistoryWindow()
            self._history_window.translate_requested.connect(self._on_translate_from_history)
        
        self._history_window.refresh()
        self._history_window.show()
        self._history_window.raise_()
        self._history_window.activateWindow()
    
    def _on_translate_from_history(self, text: str) -> None:
        """Handler khi user muốn dịch lại từ history."""
        self._logger.debug(f"Translate from history: {text[:30]}...")
        result = self._translation_controller.translate_text(text)
        if result:
            self._popup.show_result(result)
            self._popup.show_at_cursor()
    
    def _on_quit(self) -> None:
        """Handler khi thoát ứng dụng."""
        self._logger.info("Quit requested by user")
        self.stop()
        self._app.quit()
    
    def start(self) -> None:
        """Khởi động ứng dụng."""
        print("=" * 50)
        print("  Translate Immediately v1.0")
        print("=" * 50)
        print()
        print("Hướng dẫn:")
        print("  • Nhấn Ctrl+Alt và di chuột vào từ để dịch")
        print("  • Click chuột phải vào icon để xem menu")
        print("  • Nhấn ESC để đóng popup")
        print()
        print(f"Log file: {AppLogger.get_log_file_path()}")
        print()
        print("Đang khởi động...")
        
        # Khởi động các services
        self._hotkey_service.start()
        self._translation_controller.start()
        
        # Hiển thị system tray
        self._system_tray.show()
        self._system_tray.show_message(
            "Translate Immediately",
            "Ứng dụng đã sẵn sàng!\n"
            "Nhấn Ctrl+Alt + di chuột vào từ để dịch."
        )
        
        self._logger.info("Application started and ready")
        print("Đã khởi động thành công!")
        print()
    
    def stop(self) -> None:
        """Dừng ứng dụng."""
        self._logger.info("Application stopping...")
        print("Đang dừng ứng dụng...")
        
        self._hotkey_service.stop()
        self._translation_controller.stop()
        self._system_tray.hide()
        
        self._logger.info("Application stopped")
        print("Đã dừng.")
    
    def run(self) -> int:
        """
        Chạy application event loop.
        
        Returns:
            Exit code
        """
        self.start()
        return self._app.exec()


def main():
    """Entry point."""
    logger = get_logger("Main")
    
    try:
        app = Application()
        sys.exit(app.run())
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, exiting...")
        print("\nĐã nhận tín hiệu thoát.")
        sys.exit(0)
    except Exception as e:
        log_exception(logger, "Fatal error", e)
        print(f"Lỗi: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
