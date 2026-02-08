"""
History Repository - Repository Pattern
========================================
Trừu tượng hóa việc lưu trữ lịch sử tra từ.
Sử dụng SQLite làm database.

Repository Pattern:
- Che giấu chi tiết về data storage (SQL, file, API, etc.)
- Cho phép thay đổi cách lưu trữ mà không ảnh hưởng business logic
- Dễ dàng test với mock repository
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models.history_entry import HistoryEntry
from models.translate_result import TranslateResult
from core.config import Config
from core.exceptions import HistoryError


class HistoryRepository:
    """
    Repository lưu trữ lịch sử tra từ sử dụng SQLite.
    
    Usage:
        repo = HistoryRepository()
        repo.save(history_entry)
        entries = repo.get_all()
        entries = repo.search("hello")
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Khởi tạo repository.
        
        Args:
            db_path: Đường dẫn database. Nếu None, sử dụng default.
        """
        self._config = Config()
        self._db_path = db_path or self._get_default_db_path()
        self._init_database()
    
    def _get_default_db_path(self) -> Path:
        """Lấy đường dẫn database mặc định."""
        if os.name == 'nt':  # Windows
            base = Path(os.environ.get('APPDATA', ''))
        else:  # Linux/Mac
            base = Path.home() / '.local' / 'share'
        
        data_dir = base / 'translate_immediately'
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir / 'history.db'
    
    def _init_database(self) -> None:
        """Khởi tạo database schema."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_text TEXT NOT NULL,
                    translated_text TEXT NOT NULL,
                    source_lang TEXT DEFAULT 'auto',
                    target_lang TEXT DEFAULT 'vi',
                    provider TEXT DEFAULT 'googletrans',
                    timestamp TEXT NOT NULL,
                    lookup_count INTEGER DEFAULT 1,
                    is_favorite INTEGER DEFAULT 0
                )
            """)
            
            # Tạo index cho search
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_original_text 
                ON history(original_text)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON history(timestamp DESC)
            """)
    
    def _get_connection(self) -> sqlite3.Connection:
        """Lấy database connection."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn
    
    def save(self, entry: HistoryEntry) -> HistoryEntry:
        """
        Lưu một entry vào lịch sử.
        Nếu từ đã tồn tại, tăng lookup_count.
        
        Args:
            entry: HistoryEntry cần lưu
            
        Returns:
            Entry đã lưu (với ID)
        """
        if not self._config.get("history_enabled", True):
            return entry
        
        try:
            with self._get_connection() as conn:
                # Kiểm tra từ đã tồn tại chưa
                existing = conn.execute("""
                    SELECT id, lookup_count FROM history 
                    WHERE original_text = ? AND source_lang = ? AND target_lang = ?
                """, (entry.original_text, entry.source_lang, entry.target_lang)).fetchone()
                
                if existing:
                    # Cập nhật lookup_count
                    conn.execute("""
                        UPDATE history 
                        SET lookup_count = ?, translated_text = ?, timestamp = ?
                        WHERE id = ?
                    """, (
                        existing['lookup_count'] + 1,
                        entry.translated_text,
                        entry.timestamp.isoformat(),
                        existing['id']
                    ))
                    entry.id = existing['id']
                    entry.lookup_count = existing['lookup_count'] + 1
                else:
                    # Thêm mới
                    cursor = conn.execute("""
                        INSERT INTO history 
                        (original_text, translated_text, source_lang, target_lang, 
                         provider, timestamp, lookup_count, is_favorite)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        entry.original_text,
                        entry.translated_text,
                        entry.source_lang,
                        entry.target_lang,
                        entry.provider,
                        entry.timestamp.isoformat(),
                        entry.lookup_count,
                        int(entry.is_favorite)
                    ))
                    entry.id = cursor.lastrowid
                
                # Giới hạn số lượng entries
                max_items = self._config.get("history_max_items", 1000)
                conn.execute("""
                    DELETE FROM history 
                    WHERE id NOT IN (
                        SELECT id FROM history 
                        ORDER BY timestamp DESC 
                        LIMIT ?
                    )
                """, (max_items,))
                
                return entry
                
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to save history: {e}")
    
    def save_from_result(self, result: TranslateResult) -> Optional[HistoryEntry]:
        """
        Lưu từ TranslateResult vào lịch sử.
        
        Args:
            result: TranslateResult từ translator
            
        Returns:
            HistoryEntry đã lưu, hoặc None nếu result không thành công
        """
        if not result.is_successful:
            return None
        
        entry = HistoryEntry.from_translate_result(result)
        return self.save(entry)
    
    def get_all(self, limit: int = 100, offset: int = 0) -> List[HistoryEntry]:
        """
        Lấy tất cả entries, sắp xếp theo thời gian mới nhất.
        
        Args:
            limit: Số lượng tối đa
            offset: Vị trí bắt đầu (cho pagination)
        """
        try:
            with self._get_connection() as conn:
                rows = conn.execute("""
                    SELECT * FROM history 
                    ORDER BY timestamp DESC 
                    LIMIT ? OFFSET ?
                """, (limit, offset)).fetchall()
                
                return [self._row_to_entry(row) for row in rows]
                
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to get history: {e}")
    
    def search(self, keyword: str, limit: int = 50) -> List[HistoryEntry]:
        """
        Tìm kiếm trong lịch sử.
        
        Args:
            keyword: Từ khóa tìm kiếm
            limit: Số lượng tối đa
        """
        try:
            with self._get_connection() as conn:
                rows = conn.execute("""
                    SELECT * FROM history 
                    WHERE original_text LIKE ? OR translated_text LIKE ?
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (f"%{keyword}%", f"%{keyword}%", limit)).fetchall()
                
                return [self._row_to_entry(row) for row in rows]
                
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to search history: {e}")
    
    def get_favorites(self, limit: int = 100) -> List[HistoryEntry]:
        """Lấy các entries đánh dấu yêu thích."""
        try:
            with self._get_connection() as conn:
                rows = conn.execute("""
                    SELECT * FROM history 
                    WHERE is_favorite = 1
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (limit,)).fetchall()
                
                return [self._row_to_entry(row) for row in rows]
                
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to get favorites: {e}")
    
    def toggle_favorite(self, entry_id: int) -> bool:
        """
        Toggle trạng thái favorite của entry.
        
        Returns:
            Trạng thái favorite mới
        """
        try:
            with self._get_connection() as conn:
                row = conn.execute(
                    "SELECT is_favorite FROM history WHERE id = ?", 
                    (entry_id,)
                ).fetchone()
                
                if not row:
                    raise HistoryError(f"Entry {entry_id} not found")
                
                new_status = 0 if row['is_favorite'] else 1
                conn.execute(
                    "UPDATE history SET is_favorite = ? WHERE id = ?",
                    (new_status, entry_id)
                )
                
                return bool(new_status)
                
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to toggle favorite: {e}")
    
    def delete(self, entry_id: int) -> None:
        """Xóa một entry."""
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to delete entry: {e}")
    
    def clear_all(self) -> None:
        """Xóa toàn bộ lịch sử."""
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM history")
        except sqlite3.Error as e:
            raise HistoryError(f"Failed to clear history: {e}")
    
    def get_count(self) -> int:
        """Lấy tổng số entries."""
        try:
            with self._get_connection() as conn:
                row = conn.execute("SELECT COUNT(*) as count FROM history").fetchone()
                return row['count'] if row else 0
        except sqlite3.Error:
            return 0
    
    def _row_to_entry(self, row: sqlite3.Row) -> HistoryEntry:
        """Chuyển đổi database row sang HistoryEntry."""
        return HistoryEntry(
            id=row['id'],
            original_text=row['original_text'],
            translated_text=row['translated_text'],
            source_lang=row['source_lang'],
            target_lang=row['target_lang'],
            provider=row['provider'],
            timestamp=datetime.fromisoformat(row['timestamp']),
            lookup_count=row['lookup_count'],
            is_favorite=bool(row['is_favorite'])
        )
