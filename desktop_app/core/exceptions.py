"""
Custom Exceptions Module
========================
Định nghĩa các exception riêng của ứng dụng.
Giúp handle errors rõ ràng và dễ debug hơn.
"""


class TranslateImmediatelyError(Exception):
    """Base exception cho toàn bộ ứng dụng."""
    pass


class TranslationError(TranslateImmediatelyError):
    """Lỗi khi thực hiện dịch."""
    pass


class TranslatorNotFoundError(TranslateImmediatelyError):
    """Không tìm thấy translator provider."""
    pass


class TextExtractionError(TranslateImmediatelyError):
    """Lỗi khi extract text từ màn hình."""
    pass


class AudioError(TranslateImmediatelyError):
    """Lỗi khi xử lý audio."""
    pass


class ConfigError(TranslateImmediatelyError):
    """Lỗi liên quan đến configuration."""
    pass


class HistoryError(TranslateImmediatelyError):
    """Lỗi liên quan đến history storage."""
    pass
