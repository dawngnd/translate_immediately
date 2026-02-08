"""
Settings Window
================
Cửa sổ cài đặt ứng dụng.

Features:
- Cấu hình ngôn ngữ nguồn/đích
- Cấu hình hotkey
- Cấu hình popup (size, opacity, font)
- Cấu hình audio
"""

import sys
import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QApplication, QComboBox,
    QSpinBox, QCheckBox, QSlider, QGroupBox,
    QFormLayout, QTabWidget, QDoubleSpinBox,
    QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.config import Config
from core.logger import get_logger


class SettingsWindow(QWidget):
    """
    Cửa sổ cài đặt ứng dụng.
    
    Signals:
        settings_changed: Phát ra khi settings thay đổi
    """
    
    settings_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._config = Config()
        self._logger = get_logger("Settings")
        
        self._setup_ui()
        self._load_settings()
        self._connect_signals()
    
    def _setup_ui(self) -> None:
        """Thiết lập UI."""
        self.setWindowTitle("Cài đặt - Translate Immediately")
        self.setMinimumSize(500, 450)
        self.setWindowFlags(Qt.WindowType.Window)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Tab widget
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # === Tab 1: Translation Settings ===
        translation_tab = QWidget()
        translation_layout = QVBoxLayout(translation_tab)
        
        # Language group
        lang_group = QGroupBox("Ngôn ngữ")
        lang_layout = QFormLayout(lang_group)
        
        self.source_lang_combo = QComboBox()
        self.source_lang_combo.addItem("Tự động phát hiện", "auto")
        self.source_lang_combo.addItem("Tiếng Anh", "en")
        self.source_lang_combo.addItem("Tiếng Việt", "vi")
        self.source_lang_combo.addItem("Tiếng Trung", "zh-cn")
        self.source_lang_combo.addItem("Tiếng Nhật", "ja")
        self.source_lang_combo.addItem("Tiếng Hàn", "ko")
        self.source_lang_combo.addItem("Tiếng Pháp", "fr")
        self.source_lang_combo.addItem("Tiếng Đức", "de")
        lang_layout.addRow("Ngôn ngữ nguồn:", self.source_lang_combo)
        
        self.target_lang_combo = QComboBox()
        self.target_lang_combo.addItem("Tiếng Việt", "vi")
        self.target_lang_combo.addItem("Tiếng Anh", "en")
        self.target_lang_combo.addItem("Tiếng Trung", "zh-cn")
        self.target_lang_combo.addItem("Tiếng Nhật", "ja")
        self.target_lang_combo.addItem("Tiếng Hàn", "ko")
        self.target_lang_combo.addItem("Tiếng Pháp", "fr")
        self.target_lang_combo.addItem("Tiếng Đức", "de")
        lang_layout.addRow("Ngôn ngữ đích:", self.target_lang_combo)
        
        translation_layout.addWidget(lang_group)
        
        # Translator provider group
        provider_group = QGroupBox("Dịch vụ dịch")
        provider_layout = QFormLayout(provider_group)
        
        self.provider_combo = QComboBox()
        self.provider_combo.addItem("Google Translate (Miễn phí)", "googletrans")
        # Future: self.provider_combo.addItem("Google Cloud API", "google_cloud")
        # Future: self.provider_combo.addItem("DeepL", "deepl")
        provider_layout.addRow("Nhà cung cấp:", self.provider_combo)
        
        translation_layout.addWidget(provider_group)
        translation_layout.addStretch()
        
        self.tabs.addTab(translation_tab, "🌐 Dịch thuật")
        
        # === Tab 2: Popup Settings ===
        popup_tab = QWidget()
        popup_layout = QVBoxLayout(popup_tab)
        
        # Size group
        size_group = QGroupBox("Kích thước Popup")
        size_layout = QFormLayout(size_group)
        
        self.popup_width_spin = QSpinBox()
        self.popup_width_spin.setRange(250, 800)
        self.popup_width_spin.setSuffix(" px")
        size_layout.addRow("Chiều rộng:", self.popup_width_spin)
        
        self.popup_height_spin = QSpinBox()
        self.popup_height_spin.setRange(120, 600)
        self.popup_height_spin.setSuffix(" px")
        size_layout.addRow("Chiều cao:", self.popup_height_spin)
        
        self.popup_resizable_check = QCheckBox("Cho phép resize popup")
        size_layout.addRow("", self.popup_resizable_check)
        
        popup_layout.addWidget(size_group)
        
        # Appearance group
        appearance_group = QGroupBox("Giao diện")
        appearance_layout = QFormLayout(appearance_group)
        
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 24)
        self.font_size_spin.setSuffix(" px")
        appearance_layout.addRow("Cỡ chữ:", self.font_size_spin)
        
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(50, 100)
        self.opacity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.opacity_slider.setTickInterval(10)
        appearance_layout.addRow("Độ trong suốt:", self.opacity_slider)
        
        popup_layout.addWidget(appearance_group)
        
        # Auto-hide group
        autohide_group = QGroupBox("Tự động ẩn")
        autohide_layout = QFormLayout(autohide_group)
        
        self.auto_hide_check = QCheckBox("Tự động ẩn popup sau")
        autohide_layout.addRow("", self.auto_hide_check)
        
        self.auto_hide_delay_spin = QSpinBox()
        self.auto_hide_delay_spin.setRange(1, 30)
        self.auto_hide_delay_spin.setSuffix(" giây")
        autohide_layout.addRow("Thời gian:", self.auto_hide_delay_spin)
        
        popup_layout.addWidget(autohide_group)
        popup_layout.addStretch()
        
        self.tabs.addTab(popup_tab, "🪟 Popup")
        
        # === Tab 3: Audio Settings ===
        audio_tab = QWidget()
        audio_layout = QVBoxLayout(audio_tab)
        
        audio_group = QGroupBox("Phát âm")
        audio_form = QFormLayout(audio_group)
        
        self.audio_enabled_check = QCheckBox("Bật tính năng phát âm")
        audio_form.addRow("", self.audio_enabled_check)
        
        self.audio_autoplay_check = QCheckBox("Tự động phát âm khi dịch")
        audio_form.addRow("", self.audio_autoplay_check)
        
        audio_layout.addWidget(audio_group)
        audio_layout.addStretch()
        
        self.tabs.addTab(audio_tab, "🔊 Âm thanh")
        
        # === Tab 4: History Settings ===
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        
        history_group = QGroupBox("Lịch sử tra từ")
        history_form = QFormLayout(history_group)
        
        self.history_enabled_check = QCheckBox("Lưu lịch sử tra từ")
        history_form.addRow("", self.history_enabled_check)
        
        self.history_max_spin = QSpinBox()
        self.history_max_spin.setRange(100, 10000)
        self.history_max_spin.setSingleStep(100)
        self.history_max_spin.setSuffix(" mục")
        history_form.addRow("Số lượng tối đa:", self.history_max_spin)
        
        history_layout.addWidget(history_group)
        history_layout.addStretch()
        
        self.tabs.addTab(history_tab, "📜 Lịch sử")
        
        # === Buttons ===
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.reset_btn = QPushButton("Khôi phục mặc định")
        self.reset_btn.setStyleSheet("color: #ff6b6b;")
        button_layout.addWidget(self.reset_btn)
        
        self.cancel_btn = QPushButton("Hủy")
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Lưu")
        self.save_btn.setDefault(True)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 8px 20px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(self.save_btn)
        
        main_layout.addLayout(button_layout)
        
        # Style
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ccc;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def _load_settings(self) -> None:
        """Load settings từ config."""
        # Translation
        source_lang = self._config.get("source_language", "auto")
        target_lang = self._config.get("target_language", "vi")
        provider = self._config.get("translator_provider", "googletrans")
        
        self._set_combo_by_data(self.source_lang_combo, source_lang)
        self._set_combo_by_data(self.target_lang_combo, target_lang)
        self._set_combo_by_data(self.provider_combo, provider)
        
        # Popup
        self.popup_width_spin.setValue(self._config.get("popup_width", 400))
        self.popup_height_spin.setValue(self._config.get("popup_height", 200))
        self.popup_resizable_check.setChecked(self._config.get("popup_resizable", True))
        self.font_size_spin.setValue(self._config.get("popup_font_size", 14))
        self.opacity_slider.setValue(int(self._config.get("popup_opacity", 0.95) * 100))
        self.auto_hide_check.setChecked(self._config.get("popup_auto_hide", False))
        self.auto_hide_delay_spin.setValue(self._config.get("popup_auto_hide_delay", 5))
        
        # Audio
        self.audio_enabled_check.setChecked(self._config.get("audio_enabled", True))
        self.audio_autoplay_check.setChecked(self._config.get("audio_auto_play", False))
        
        # History
        self.history_enabled_check.setChecked(self._config.get("history_enabled", True))
        self.history_max_spin.setValue(self._config.get("history_max_items", 1000))
    
    def _set_combo_by_data(self, combo: QComboBox, data: str) -> None:
        """Set combo box selection by data value."""
        for i in range(combo.count()):
            if combo.itemData(i) == data:
                combo.setCurrentIndex(i)
                return
    
    def _connect_signals(self) -> None:
        """Kết nối signals."""
        self.save_btn.clicked.connect(self._save_settings)
        self.cancel_btn.clicked.connect(self.close)
        self.reset_btn.clicked.connect(self._reset_settings)
    
    def _save_settings(self) -> None:
        """Lưu settings."""
        # Translation
        self._config.set("source_language", self.source_lang_combo.currentData(), auto_save=False)
        self._config.set("target_language", self.target_lang_combo.currentData(), auto_save=False)
        self._config.set("translator_provider", self.provider_combo.currentData(), auto_save=False)
        
        # Popup
        self._config.set("popup_width", self.popup_width_spin.value(), auto_save=False)
        self._config.set("popup_height", self.popup_height_spin.value(), auto_save=False)
        self._config.set("popup_resizable", self.popup_resizable_check.isChecked(), auto_save=False)
        self._config.set("popup_font_size", self.font_size_spin.value(), auto_save=False)
        self._config.set("popup_opacity", self.opacity_slider.value() / 100.0, auto_save=False)
        self._config.set("popup_auto_hide", self.auto_hide_check.isChecked(), auto_save=False)
        self._config.set("popup_auto_hide_delay", self.auto_hide_delay_spin.value(), auto_save=False)
        
        # Audio
        self._config.set("audio_enabled", self.audio_enabled_check.isChecked(), auto_save=False)
        self._config.set("audio_auto_play", self.audio_autoplay_check.isChecked(), auto_save=False)
        
        # History
        self._config.set("history_enabled", self.history_enabled_check.isChecked(), auto_save=False)
        self._config.set("history_max_items", self.history_max_spin.value(), auto_save=False)
        
        # Save all
        self._config.save()
        
        self._logger.info("Settings saved")
        self.settings_changed.emit()
        
        QMessageBox.information(self, "Thành công", "Đã lưu cài đặt!\nMột số thay đổi cần khởi động lại ứng dụng.")
        self.close()
    
    def _reset_settings(self) -> None:
        """Reset về mặc định."""
        reply = QMessageBox.question(
            self, 
            "Xác nhận",
            "Bạn có chắc muốn khôi phục tất cả cài đặt về mặc định?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self._config.reset()
            self._load_settings()
            self._logger.info("Settings reset to defaults")


# Test standalone
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SettingsWindow()
    window.show()
    sys.exit(app.exec())
