"""
Language Model
==============
Chứa thông tin về ngôn ngữ.
"""

from dataclasses import dataclass


@dataclass
class Language:
    """
    Thông tin một ngôn ngữ.
    
    Attributes:
        code: Mã ngôn ngữ (vd: "en", "vi")
        name: Tên tiếng Anh (vd: "English", "Vietnamese")
        native_name: Tên bản địa (vd: "Tiếng Việt")
    """
    
    code: str
    name: str
    native_name: str = ""
    
    def __str__(self) -> str:
        if self.native_name:
            return f"{self.name} ({self.native_name})"
        return self.name
    
    def __hash__(self) -> int:
        return hash(self.code)
    
    def __eq__(self, other) -> bool:
        if isinstance(other, Language):
            return self.code == other.code
        return False


# Các ngôn ngữ phổ biến
COMMON_LANGUAGES = [
    Language("auto", "Auto Detect", "Tự động"),
    Language("vi", "Vietnamese", "Tiếng Việt"),
    Language("en", "English", "English"),
    Language("zh-cn", "Chinese (Simplified)", "简体中文"),
    Language("zh-tw", "Chinese (Traditional)", "繁體中文"),
    Language("ja", "Japanese", "日本語"),
    Language("ko", "Korean", "한국어"),
    Language("fr", "French", "Français"),
    Language("de", "German", "Deutsch"),
    Language("es", "Spanish", "Español"),
    Language("ru", "Russian", "Русский"),
    Language("th", "Thai", "ไทย"),
]
