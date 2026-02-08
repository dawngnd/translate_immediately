"""
History Window
==============
Cửa sổ hiển thị lịch sử tra từ.

Features:
- Hiển thị danh sách lịch sử dịch
- Tìm kiếm trong lịch sử
- Xóa từng mục hoặc xóa tất cả
- Đánh dấu yêu thích
"""

import sys
import os
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QApplication, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QMessageBox, QMenu
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QAction

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from repositories.history_repository import HistoryRepository
from core.logger import get_logger


class HistoryWindow(QWidget):
    """
    Cửa sổ hiển thị lịch sử tra từ.
    
    Signals:
        translate_requested: Phát ra khi user muốn dịch lại một từ
    """
    
    translate_requested = pyqtSignal(str)  # original_text
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._history_repo = HistoryRepository()
        self._logger = get_logger("History")
        self._current_page = 0
        self._page_size = 50
        
        self._setup_ui()
        self._connect_signals()
        self._load_history()
    
    def _setup_ui(self) -> None:
        """Thiết lập UI."""
        self.setWindowTitle("Lịch sử tra từ - Translate Immediately")
        self.setMinimumSize(700, 500)
        self.setWindowFlags(Qt.WindowType.Window)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # === Header ===
        header_layout = QHBoxLayout()
        
        title_label = QLabel("📜 Lịch sử tra từ")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Stats
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("color: #666;")
        header_layout.addWidget(self.stats_label)
        
        main_layout.addLayout(header_layout)
        
        # === Search bar ===
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Tìm kiếm trong lịch sử...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 1px solid #ccc;
                border-radius: 6px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
            }
        """)
        search_layout.addWidget(self.search_input)
        
        self.search_btn = QPushButton("Tìm")
        self.search_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        search_layout.addWidget(self.search_btn)
        
        self.show_favorites_btn = QPushButton("⭐ Yêu thích")
        self.show_favorites_btn.setCheckable(True)
        self.show_favorites_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                border: 1px solid #ccc;
                border-radius: 6px;
            }
            QPushButton:checked {
                background-color: #fff3cd;
                border-color: #ffc107;
            }
        """)
        search_layout.addWidget(self.show_favorites_btn)
        
        main_layout.addLayout(search_layout)
        
        # === Table ===
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Ngày", "Từ gốc", "Bản dịch", "Ngôn ngữ", "⭐"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 6px;
                gridline-color: #eee;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: black;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #ddd;
                font-weight: bold;
            }
        """)
        main_layout.addWidget(self.table)
        
        # === Pagination ===
        pagination_layout = QHBoxLayout()
        
        self.prev_btn = QPushButton("◀ Trước")
        self.prev_btn.setEnabled(False)
        pagination_layout.addWidget(self.prev_btn)
        
        self.page_label = QLabel("Trang 1")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pagination_layout.addWidget(self.page_label, 1)
        
        self.next_btn = QPushButton("Sau ▶")
        pagination_layout.addWidget(self.next_btn)
        
        main_layout.addLayout(pagination_layout)
        
        # === Action buttons ===
        action_layout = QHBoxLayout()
        
        self.clear_all_btn = QPushButton("🗑️ Xóa tất cả")
        self.clear_all_btn.setStyleSheet("color: #ff6b6b;")
        action_layout.addWidget(self.clear_all_btn)
        
        action_layout.addStretch()
        
        self.close_btn = QPushButton("Đóng")
        self.close_btn.setStyleSheet("""
            QPushButton {
                padding: 8px 20px;
                border: 1px solid #ccc;
                border-radius: 6px;
            }
        """)
        action_layout.addWidget(self.close_btn)
        
        main_layout.addLayout(action_layout)
    
    def _connect_signals(self) -> None:
        """Kết nối signals."""
        self.search_btn.clicked.connect(self._search)
        self.search_input.returnPressed.connect(self._search)
        self.show_favorites_btn.clicked.connect(self._load_history)
        self.prev_btn.clicked.connect(self._prev_page)
        self.next_btn.clicked.connect(self._next_page)
        self.clear_all_btn.clicked.connect(self._clear_all)
        self.close_btn.clicked.connect(self.close)
        self.table.customContextMenuRequested.connect(self._show_context_menu)
        self.table.doubleClicked.connect(self._on_double_click)
    
    def _load_history(self) -> None:
        """Load lịch sử từ database."""
        self.table.setRowCount(0)
        
        # Get history
        if self.show_favorites_btn.isChecked():
            entries = self._history_repo.get_favorites(self._page_size)
            total = len(entries)
        else:
            search_query = self.search_input.text().strip()
            if search_query:
                entries = self._history_repo.search(
                    search_query, 
                    limit=self._page_size
                )
                total = len(entries)  # Approximation
            else:
                entries = self._history_repo.get_all(
                    limit=self._page_size,
                    offset=self._current_page * self._page_size
                )
                total = self._history_repo.get_count()
        
        # Update stats
        self.stats_label.setText(f"Tổng: {total} mục")
        
        # Populate table
        for entry in entries:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Date - use timestamp attribute
            date_str = entry.timestamp.strftime("%d/%m/%Y %H:%M") if entry.timestamp else ""
            date_item = QTableWidgetItem(date_str)
            date_item.setData(Qt.ItemDataRole.UserRole, entry.id)
            self.table.setItem(row, 0, date_item)
            
            # Original text
            orig_text = entry.original_text
            display_orig = orig_text[:50] + "..." if len(orig_text) > 50 else orig_text
            self.table.setItem(row, 1, QTableWidgetItem(display_orig))
            
            # Translated text
            trans_text = entry.translated_text
            display_trans = trans_text[:50] + "..." if len(trans_text) > 50 else trans_text
            self.table.setItem(row, 2, QTableWidgetItem(display_trans))
            
            # Languages
            lang_text = f"{entry.source_lang} → {entry.target_lang}"
            self.table.setItem(row, 3, QTableWidgetItem(lang_text))
            
            # Favorite
            fav_item = QTableWidgetItem("⭐" if entry.is_favorite else "")
            fav_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, fav_item)
        
        # Update pagination
        self._update_pagination(total)
    
    def _update_pagination(self, total: int) -> None:
        """Cập nhật pagination."""
        total_pages = max(1, (total + self._page_size - 1) // self._page_size)
        current = self._current_page + 1
        
        self.page_label.setText(f"Trang {current}/{total_pages}")
        self.prev_btn.setEnabled(self._current_page > 0)
        self.next_btn.setEnabled(current < total_pages)
    
    def _search(self) -> None:
        """Tìm kiếm."""
        self._current_page = 0
        self._load_history()
    
    def _prev_page(self) -> None:
        """Trang trước."""
        if self._current_page > 0:
            self._current_page -= 1
            self._load_history()
    
    def _next_page(self) -> None:
        """Trang sau."""
        self._current_page += 1
        self._load_history()
    
    def _clear_all(self) -> None:
        """Xóa tất cả lịch sử."""
        reply = QMessageBox.question(
            self,
            "Xác nhận",
            "Bạn có chắc muốn xóa TẤT CẢ lịch sử tra từ?\nHành động này không thể hoàn tác!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self._history_repo.clear_all()
            self._load_history()
            self._logger.info("All history cleared")
    
    def _show_context_menu(self, pos) -> None:
        """Hiển thị context menu."""
        row = self.table.rowAt(pos.y())
        if row < 0:
            return
        
        menu = QMenu(self)
        
        translate_action = QAction("🔄 Dịch lại", self)
        translate_action.triggered.connect(lambda: self._translate_again(row))
        menu.addAction(translate_action)
        
        menu.addSeparator()
        
        favorite_action = QAction("⭐ Đánh dấu yêu thích", self)
        favorite_action.triggered.connect(lambda: self._toggle_favorite(row))
        menu.addAction(favorite_action)
        
        menu.addSeparator()
        
        delete_action = QAction("🗑️ Xóa", self)
        delete_action.triggered.connect(lambda: self._delete_entry(row))
        menu.addAction(delete_action)
        
        menu.exec(self.table.viewport().mapToGlobal(pos))
    
    def _on_double_click(self, index) -> None:
        """Handle double-click để dịch lại."""
        row = index.row()
        self._translate_again(row)
    
    def _translate_again(self, row: int) -> None:
        """Dịch lại từ đã chọn."""
        original_item = self.table.item(row, 1)
        if original_item:
            text = original_item.text().rstrip("...")
            self.translate_requested.emit(text)
    
    def _toggle_favorite(self, row: int) -> None:
        """Toggle trạng thái yêu thích."""
        date_item = self.table.item(row, 0)
        if date_item:
            entry_id = date_item.data(Qt.ItemDataRole.UserRole)
            if entry_id:
                self._history_repo.toggle_favorite(entry_id)
                self._load_history()
    
    def _delete_entry(self, row: int) -> None:
        """Xóa một mục."""
        date_item = self.table.item(row, 0)
        if date_item:
            entry_id = date_item.data(Qt.ItemDataRole.UserRole)
            if entry_id:
                self._history_repo.delete(entry_id)
                self._load_history()
    
    def refresh(self) -> None:
        """Refresh lịch sử."""
        self._load_history()


# Test standalone
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HistoryWindow()
    window.show()
    sys.exit(app.exec())
