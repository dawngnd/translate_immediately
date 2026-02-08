"""
HistoryEntry Model
==================
Chứa thông tin một mục trong lịch sử tra từ.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class HistoryEntry:
    """
    Một entry trong lịch sử tra từ.
    
    Attributes:
        id: ID trong database (auto-generated)
        original_text: Text gốc
        translated_text: Kết quả dịch
        source_lang: Ngôn ngữ nguồn
        target_lang: Ngôn ngữ đích
        provider: Nguồn dịch
        timestamp: Thời điểm tra từ
        lookup_count: Số lần tra từ này
        is_favorite: Đánh dấu yêu thích
    """
    
    original_text: str
    translated_text: str
    source_lang: str = "auto"
    target_lang: str = "vi"
    provider: str = "googletrans"
    timestamp: datetime = field(default_factory=datetime.now)
    lookup_count: int = 1
    is_favorite: bool = False
    id: Optional[int] = None
    
    def to_dict(self) -> dict:
        """Chuyển sang dictionary."""
        return {
            "id": self.id,
            "original_text": self.original_text,
            "translated_text": self.translated_text,
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "provider": self.provider,
            "timestamp": self.timestamp.isoformat(),
            "lookup_count": self.lookup_count,
            "is_favorite": self.is_favorite,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'HistoryEntry':
        """Tạo từ dictionary."""
        data = data.copy()
        if isinstance(data.get("timestamp"), str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)
    
    @classmethod
    def from_translate_result(cls, result) -> 'HistoryEntry':
        """
        Tạo HistoryEntry từ TranslateResult.
        
        Args:
            result: TranslateResult object
        """
        return cls(
            original_text=result.original_text,
            translated_text=result.translated_text,
            source_lang=result.source_lang,
            target_lang=result.target_lang,
            provider=result.provider,
            timestamp=result.timestamp,
        )
