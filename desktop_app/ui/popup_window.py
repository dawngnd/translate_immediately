"""
Popup Window
============
Popup hiển thị kết quả dịch.
Sử dụng PyQt6 để tạo frameless window.

Features:
- Hiển thị gần con trỏ chuột
- Có thể kéo thả di chuyển
- Có thể resize bằng cách kéo viền
- Đóng bằng ESC hoặc click ra ngoài
- Nút phát âm, copy, yêu thích
"""

import sys
import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QApplication, QGraphicsDropShadowEffect,
    QSizeGrip
)
from PyQt6.QtCore import Qt, QPoint, pyqtSignal, QTimer, QSize, QRect
from PyQt6.QtGui import QFont, QCursor, QColor, QKeyEvent, QMouseEvent

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.translate_result import TranslateResult
from core.config import Config


class PopupWindow(QWidget):
    """
    Frameless popup window hiển thị kết quả dịch.
    
    Signals:
        audio_requested: Phát ra khi user bấm nút phát âm
        copy_requested: Phát ra khi user bấm nút copy
        favorite_requested: Phát ra khi user bấm nút yêu thích
        closed: Phát ra khi popup đóng
    
    Usage:
        popup = PopupWindow()
        popup.show_result(translate_result)
        popup.show_at_cursor()
    """
    
    # Signals (giống Observer pattern, nhưng theo cách của Qt)
    audio_requested = pyqtSignal(str, str)  # (text, lang)
    copy_requested = pyqtSignal(str)  # (text)
    favorite_requested = pyqtSignal()
    closed = pyqtSignal()
    
    # Resize edge detection margin (pixels)
    RESIZE_MARGIN = 8
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._config = Config()
        self._result: TranslateResult = None
        self._drag_position: QPoint = None
        self._auto_hide_timer = QTimer(self)
        
        # Resize state
        self._resizing = False
        self._resize_edge = None  # 'left', 'right', 'top', 'bottom', 'topleft', etc.
        self._resize_start_pos = None
        self._resize_start_geometry = None
        
        self._setup_ui()
        self._setup_style()
        self._connect_signals()
        self._apply_size_constraints()
    
    def _apply_size_constraints(self) -> None:
        """Áp dụng size constraints từ config."""
        min_width = self._config.get("popup_min_width", 250)
        min_height = self._config.get("popup_min_height", 120)
        max_width = self._config.get("popup_max_width", 800)
        max_height = self._config.get("popup_max_height", 600)
        
        self.setMinimumSize(min_width, min_height)
        self.setMaximumSize(max_width, max_height)
        
        # Set default size
        default_width = self._config.get("popup_width", 400)
        default_height = self._config.get("popup_height", 200)
        self.resize(default_width, default_height)
    
    def _setup_ui(self) -> None:
        """Thiết lập UI components."""
        # Frameless window với flags
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool  # Không hiện trên taskbar
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Enable mouse tracking for resize cursor
        self.setMouseTracking(True)
        
        # Main container với bo góc
        self.container = QFrame(self)
        self.container.setObjectName("container")
        self.container.setMouseTracking(True)
        
        # Layout chính
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.container)
        
        # Layout trong container
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(12, 10, 12, 10)
        container_layout.setSpacing(8)
        
        # === Header: Original text + language ===
        header_layout = QHBoxLayout()
        
        self.original_label = QLabel()
        self.original_label.setObjectName("originalLabel")
        self.original_label.setWordWrap(True)
        header_layout.addWidget(self.original_label, 1)
        
        self.lang_label = QLabel()
        self.lang_label.setObjectName("langLabel")
        header_layout.addWidget(self.lang_label)
        
        container_layout.addLayout(header_layout)
        
        # === Divider ===
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setObjectName("divider")
        container_layout.addWidget(divider)
        
        # === Translated text ===
        self.translated_label = QLabel()
        self.translated_label.setObjectName("translatedLabel")
        self.translated_label.setWordWrap(True)
        container_layout.addWidget(self.translated_label, 1)  # Stretch
        
        # === Pronunciation (optional) ===
        self.pronunciation_label = QLabel()
        self.pronunciation_label.setObjectName("pronunciationLabel")
        self.pronunciation_label.setWordWrap(True)
        self.pronunciation_label.hide()
        container_layout.addWidget(self.pronunciation_label)
        
        # === Action buttons ===
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        self.audio_btn = QPushButton("🔊")
        self.audio_btn.setObjectName("actionBtn")
        self.audio_btn.setToolTip("Phát âm")
        self.audio_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        button_layout.addWidget(self.audio_btn)
        
        self.copy_btn = QPushButton("📋")
        self.copy_btn.setObjectName("actionBtn")
        self.copy_btn.setToolTip("Sao chép")
        self.copy_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        button_layout.addWidget(self.copy_btn)
        
        self.favorite_btn = QPushButton("⭐")
        self.favorite_btn.setObjectName("actionBtn")
        self.favorite_btn.setToolTip("Thêm vào yêu thích")
        self.favorite_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        button_layout.addWidget(self.favorite_btn)
        
        button_layout.addStretch()
        
        # Size grip indicator (bottom-right corner)
        self.size_label = QLabel("⤡")
        self.size_label.setObjectName("sizeGrip")
        self.size_label.setToolTip("Kéo để resize")
        button_layout.addWidget(self.size_label)
        
        self.close_btn = QPushButton("✕")
        self.close_btn.setObjectName("closeBtn")
        self.close_btn.setToolTip("Đóng (ESC)")
        self.close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        button_layout.addWidget(self.close_btn)
        
        container_layout.addLayout(button_layout)
        
        # === Error label (hidden by default) ===
        self.error_label = QLabel()
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        container_layout.addWidget(self.error_label)
        
        # Drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 4)
        self.container.setGraphicsEffect(shadow)
    
    def _setup_style(self) -> None:
        """Thiết lập CSS style."""
        opacity = self._config.get("popup_opacity", 0.95)
        font_size = self._config.get("popup_font_size", 14)
        
        self.setStyleSheet(f"""
            #container {{
                background-color: rgba(30, 30, 30, {int(opacity * 255)});
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }}
            
            #originalLabel {{
                color: #999;
                font-size: {font_size - 2}px;
            }}
            
            #langLabel {{
                color: #666;
                font-size: {font_size - 3}px;
                padding: 2px 6px;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 4px;
            }}
            
            #divider {{
                background-color: rgba(255, 255, 255, 0.1);
                max-height: 1px;
            }}
            
            #translatedLabel {{
                color: #fff;
                font-size: {font_size + 2}px;
                font-weight: 500;
            }}
            
            #pronunciationLabel {{
                color: #888;
                font-size: {font_size - 2}px;
                font-style: italic;
            }}
            
            #actionBtn {{
                background: transparent;
                border: none;
                font-size: 16px;
                padding: 4px 8px;
                border-radius: 4px;
            }}
            
            #actionBtn:hover {{
                background: rgba(255, 255, 255, 0.1);
            }}
            
            #sizeGrip {{
                color: #444;
                font-size: 12px;
                padding: 0px 4px;
            }}
            
            #closeBtn {{
                background: transparent;
                border: none;
                color: #666;
                font-size: 14px;
                padding: 4px 8px;
                border-radius: 4px;
            }}
            
            #closeBtn:hover {{
                background: rgba(255, 100, 100, 0.3);
                color: #fff;
            }}
            
            #errorLabel {{
                color: #ff6b6b;
                font-size: {font_size - 1}px;
            }}
        """)
    
    def _connect_signals(self) -> None:
        """Kết nối signals với slots."""
        self.audio_btn.clicked.connect(self._on_audio_click)
        self.copy_btn.clicked.connect(self._on_copy_click)
        self.favorite_btn.clicked.connect(self._on_favorite_click)
        self.close_btn.clicked.connect(self.hide_popup)
        
        # Auto hide timer
        self._auto_hide_timer.timeout.connect(self.hide_popup)
    
    def _get_resize_edge(self, pos: QPoint) -> str:
        """
        Xác định edge nào đang được hover để resize.
        
        Returns:
            Edge name: 'left', 'right', 'top', 'bottom', 
                      'topleft', 'topright', 'bottomleft', 'bottomright'
            or None nếu không ở vùng resize
        """
        if not self._config.get("popup_resizable", True):
            return None
        
        rect = self.rect()
        margin = self.RESIZE_MARGIN
        
        left = pos.x() < margin
        right = pos.x() > rect.width() - margin
        top = pos.y() < margin
        bottom = pos.y() > rect.height() - margin
        
        if top and left:
            return 'topleft'
        elif top and right:
            return 'topright'
        elif bottom and left:
            return 'bottomleft'
        elif bottom and right:
            return 'bottomright'
        elif left:
            return 'left'
        elif right:
            return 'right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        return None
    
    def _update_cursor(self, edge: str) -> None:
        """Cập nhật cursor dựa trên edge."""
        cursors = {
            'left': Qt.CursorShape.SizeHorCursor,
            'right': Qt.CursorShape.SizeHorCursor,
            'top': Qt.CursorShape.SizeVerCursor,
            'bottom': Qt.CursorShape.SizeVerCursor,
            'topleft': Qt.CursorShape.SizeFDiagCursor,
            'bottomright': Qt.CursorShape.SizeFDiagCursor,
            'topright': Qt.CursorShape.SizeBDiagCursor,
            'bottomleft': Qt.CursorShape.SizeBDiagCursor,
        }
        if edge in cursors:
            self.setCursor(cursors[edge])
        else:
            self.unsetCursor()
    
    def show_result(self, result: TranslateResult) -> None:
        """
        Hiển thị kết quả dịch.
        
        Args:
            result: TranslateResult object
        """
        self._result = result
        
        if result.is_successful:
            self.original_label.setText(result.original_text)
            self.translated_label.setText(result.translated_text)
            
            # Language label
            lang_text = f"{result.source_lang_name} → {result.target_lang_name}"
            self.lang_label.setText(lang_text)
            
            # Pronunciation
            if result.pronunciation:
                self.pronunciation_label.setText(f"/{result.pronunciation}/")
                self.pronunciation_label.show()
            else:
                self.pronunciation_label.hide()
            
            self.error_label.hide()
            self.translated_label.show()
        else:
            self.original_label.setText(result.original_text)
            self.translated_label.hide()
            self.pronunciation_label.hide()
            self.error_label.setText(f"❌ {result.error_message}")
            self.error_label.show()
    
    def show_at_cursor(self, offset: int = 15) -> None:
        """
        Hiển thị popup gần vị trí con trỏ chuột.
        
        Args:
            offset: Khoảng cách từ cursor (pixels)
        """
        cursor_pos = QCursor.pos()
        
        # Lấy kích thước màn hình
        screen = QApplication.screenAt(cursor_pos)
        if screen:
            screen_rect = screen.availableGeometry()
        else:
            screen_rect = QApplication.primaryScreen().availableGeometry()
        
        # Tính vị trí popup
        x = cursor_pos.x() + offset
        y = cursor_pos.y() + offset
        
        # Đảm bảo không vượt ra ngoài màn hình
        popup_width = self.width()
        popup_height = self.height()
        
        if x + popup_width > screen_rect.right():
            x = cursor_pos.x() - popup_width - offset
        
        if y + popup_height > screen_rect.bottom():
            y = cursor_pos.y() - popup_height - offset
        
        self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()
        
        # Auto hide nếu được bật
        if self._config.get("popup_auto_hide", False):
            delay = self._config.get("popup_auto_hide_delay", 5) * 1000
            self._auto_hide_timer.start(delay)
    
    def hide_popup(self) -> None:
        """Ẩn popup."""
        self._auto_hide_timer.stop()
        self.hide()
        self.closed.emit()
    
    def save_current_size(self) -> None:
        """Lưu kích thước hiện tại vào config."""
        self._config.set("popup_width", self.width())
        self._config.set("popup_height", self.height())
    
    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle phím ESC để đóng popup."""
        if event.key() == Qt.Key.Key_Escape:
            self.hide_popup()
        else:
            super().keyPressEvent(event)
    
    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Bắt đầu kéo thả hoặc resize."""
        if event.button() == Qt.MouseButton.LeftButton:
            edge = self._get_resize_edge(event.pos())
            
            if edge:
                # Bắt đầu resize
                self._resizing = True
                self._resize_edge = edge
                self._resize_start_pos = event.globalPosition().toPoint()
                self._resize_start_geometry = self.geometry()
            else:
                # Bắt đầu drag
                self._drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            
            event.accept()
    
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Di chuyển popup hoặc resize."""
        if self._resizing and self._resize_edge:
            # Thực hiện resize
            self._do_resize(event.globalPosition().toPoint())
            event.accept()
        elif event.buttons() == Qt.MouseButton.LeftButton and self._drag_position:
            # Di chuyển popup
            self.move(event.globalPosition().toPoint() - self._drag_position)
            event.accept()
        else:
            # Cập nhật cursor khi hover
            edge = self._get_resize_edge(event.pos())
            self._update_cursor(edge)
    
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        """Kết thúc resize hoặc drag."""
        if self._resizing:
            self._resizing = False
            self._resize_edge = None
            self._resize_start_pos = None
            self._resize_start_geometry = None
            # Lưu size mới
            self.save_current_size()
        
        self._drag_position = None
        event.accept()
    
    def _do_resize(self, global_pos: QPoint) -> None:
        """Thực hiện resize dựa trên vị trí chuột."""
        if not self._resize_start_geometry or not self._resize_start_pos:
            return
        
        delta = global_pos - self._resize_start_pos
        geo = QRect(self._resize_start_geometry)
        
        min_w = self.minimumWidth()
        min_h = self.minimumHeight()
        max_w = self.maximumWidth()
        max_h = self.maximumHeight()
        
        edge = self._resize_edge
        
        # Resize theo edge
        if 'right' in edge:
            new_width = geo.width() + delta.x()
            geo.setWidth(max(min_w, min(max_w, new_width)))
        
        if 'bottom' in edge:
            new_height = geo.height() + delta.y()
            geo.setHeight(max(min_h, min(max_h, new_height)))
        
        if 'left' in edge:
            new_width = geo.width() - delta.x()
            if min_w <= new_width <= max_w:
                geo.setLeft(geo.left() + delta.x())
        
        if 'top' in edge:
            new_height = geo.height() - delta.y()
            if min_h <= new_height <= max_h:
                geo.setTop(geo.top() + delta.y())
        
        self.setGeometry(geo)
    
    def _on_audio_click(self) -> None:
        """Handle click nút phát âm."""
        if self._result and self._result.is_successful:
            self.audio_requested.emit(
                self._result.original_text,
                self._result.source_lang
            )
    
    def _on_copy_click(self) -> None:
        """Handle click nút copy."""
        if self._result and self._result.is_successful:
            self.copy_requested.emit(self._result.translated_text)
    
    def _on_favorite_click(self) -> None:
        """Handle click nút yêu thích."""
        self.favorite_requested.emit()


# Test popup standalone
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    popup = PopupWindow()
    
    # Test với fake result
    result = TranslateResult(
        original_text="Hello, world! This is a longer text to test the resize functionality of the popup window.",
        translated_text="Xin chào, thế giới! Đây là đoạn văn bản dài hơn để test chức năng resize của popup.",
        source_lang="en",
        target_lang="vi",
        source_lang_name="English",
        target_lang_name="Vietnamese",
        pronunciation="həˈloʊ wɜːrld"
    )
    
    popup.show_result(result)
    popup.show_at_cursor()
    
    sys.exit(app.exec())

