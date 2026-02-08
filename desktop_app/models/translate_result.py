"""
TranslateResult Model - Data Transfer Object (DTO)
===================================================
Chứa kết quả dịch trả về từ translator service.
Sử dụng dataclass để tự động generate __init__, __repr__, __eq__, etc.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class TranslateResult:
    """
    DTO chứa kết quả dịch.
    
    Attributes:
        original_text: Text gốc cần dịch
        translated_text: Kết quả dịch
        source_lang: Ngôn ngữ nguồn (code, vd: "en")
        target_lang: Ngôn ngữ đích (code, vd: "vi")
        source_lang_name: Tên ngôn ngữ nguồn (vd: "English")
        target_lang_name: Tên ngôn ngữ đích (vd: "Vietnamese")
        pronunciation: Phiên âm (nếu có)
        audio_url: URL audio phát âm
        definitions: Các định nghĩa (cho từ đơn)
        examples: Ví dụ sử dụng
        provider: Nguồn dịch đã sử dụng
        timestamp: Thời điểm dịch
        is_successful: Dịch thành công hay không
        error_message: Thông báo lỗi (nếu thất bại)
    """
    
    original_text: str
    translated_text: str
    source_lang: str = "auto"
    target_lang: str = "vi"
    source_lang_name: str = ""
    target_lang_name: str = ""
    pronunciation: Optional[str] = None
    audio_url: Optional[str] = None
    definitions: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    provider: str = "unknown"
    timestamp: datetime = field(default_factory=datetime.now)
    is_successful: bool = True
    error_message: Optional[str] = None
    
    @classmethod
    def error(cls, original_text: str, error_message: str, 
              source_lang: str = "auto", target_lang: str = "vi",
              provider: str = "unknown") -> 'TranslateResult':
        """
        Factory method tạo TranslateResult cho trường hợp lỗi.
        
        Example:
            result = TranslateResult.error("hello", "Network error")
        """
        return cls(
            original_text=original_text,
            translated_text="",
            source_lang=source_lang,
            target_lang=target_lang,
            provider=provider,
            is_successful=False,
            error_message=error_message
        )
    
    def to_dict(self) -> dict:
        """Chuyển sang dictionary (để lưu JSON)."""
        return {
            "original_text": self.original_text,
            "translated_text": self.translated_text,
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "source_lang_name": self.source_lang_name,
            "target_lang_name": self.target_lang_name,
            "pronunciation": self.pronunciation,
            "audio_url": self.audio_url,
            "definitions": self.definitions,
            "examples": self.examples,
            "provider": self.provider,
            "timestamp": self.timestamp.isoformat(),
            "is_successful": self.is_successful,
            "error_message": self.error_message,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'TranslateResult':
        """Tạo TranslateResult từ dictionary."""
        data = data.copy()
        if isinstance(data.get("timestamp"), str):
            data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)
