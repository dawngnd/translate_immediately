"""
Logger Module
=============
Centralized logging cho toàn bộ ứng dụng.
Ghi log ra file và console với các level khác nhau.

Log files được lưu tại:
- Linux: ~/.local/share/translate_immediately/logs/
- Windows: %APPDATA%/translate_immediately/logs/

Log levels:
- DEBUG: Chi tiết nhất, dùng khi debug
- INFO: Thông tin hoạt động bình thường
- WARNING: Cảnh báo, không phải lỗi
- ERROR: Lỗi, ứng dụng vẫn chạy được
- CRITICAL: Lỗi nghiêm trọng
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from logging.handlers import RotatingFileHandler
from typing import Optional


class AppLogger:
    """
    Singleton Logger cho ứng dụng.
    
    Usage:
        logger = AppLogger.get_logger("ServiceName")
        logger.info("Message")
        logger.error("Error message", exc_info=True)
    """
    
    _initialized: bool = False
    _log_dir: Optional[Path] = None
    _console_handler: Optional[logging.Handler] = None
    _file_handler: Optional[logging.Handler] = None
    
    # Format cho log
    LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
    DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
    
    # Kích thước file log tối đa (5MB)
    MAX_LOG_SIZE = 5 * 1024 * 1024
    # Số file backup
    BACKUP_COUNT = 3
    
    @classmethod
    def _get_log_dir(cls) -> Path:
        """Lấy thư mục lưu log."""
        if cls._log_dir:
            return cls._log_dir
        
        if os.name == 'nt':  # Windows
            base = Path(os.environ.get('APPDATA', ''))
        else:  # Linux/Mac
            base = Path.home() / '.local' / 'share'
        
        cls._log_dir = base / 'translate_immediately' / 'logs'
        cls._log_dir.mkdir(parents=True, exist_ok=True)
        return cls._log_dir
    
    @classmethod
    def _initialize(cls, log_level: int = logging.INFO) -> None:
        """Khởi tạo logging system."""
        if cls._initialized:
            return
        
        # Root logger
        root_logger = logging.getLogger('TranslateImm')
        root_logger.setLevel(logging.DEBUG)  # Capture all, filter ở handlers
        
        # === Console Handler ===
        cls._console_handler = logging.StreamHandler(sys.stdout)
        cls._console_handler.setLevel(log_level)
        cls._console_handler.setFormatter(logging.Formatter(
            fmt=cls.LOG_FORMAT,
            datefmt=cls.DATE_FORMAT
        ))
        root_logger.addHandler(cls._console_handler)
        
        # === File Handler (Rotating) ===
        log_file = cls._get_log_dir() / f"app_{datetime.now().strftime('%Y%m%d')}.log"
        cls._file_handler = RotatingFileHandler(
            filename=str(log_file),
            maxBytes=cls.MAX_LOG_SIZE,
            backupCount=cls.BACKUP_COUNT,
            encoding='utf-8'
        )
        cls._file_handler.setLevel(logging.DEBUG)  # Log everything to file
        cls._file_handler.setFormatter(logging.Formatter(
            fmt=cls.LOG_FORMAT,
            datefmt=cls.DATE_FORMAT
        ))
        root_logger.addHandler(cls._file_handler)
        
        cls._initialized = True
    
    @classmethod
    def get_logger(cls, name: str, log_level: int = logging.INFO) -> logging.Logger:
        """
        Lấy logger cho một component.
        
        Args:
            name: Tên component (e.g., "Translator", "HotkeyService")
            log_level: Log level cho console (mặc định INFO)
            
        Returns:
            Logger instance
        """
        cls._initialize(log_level)
        return logging.getLogger(f'TranslateImm.{name}')
    
    @classmethod
    def set_console_level(cls, level: int) -> None:
        """Thay đổi log level cho console output."""
        if cls._console_handler:
            cls._console_handler.setLevel(level)
    
    @classmethod
    def get_log_file_path(cls) -> Path:
        """Lấy đường dẫn file log hiện tại."""
        return cls._get_log_dir() / f"app_{datetime.now().strftime('%Y%m%d')}.log"


# === Convenience functions ===

def get_logger(name: str) -> logging.Logger:
    """Shortcut để lấy logger."""
    return AppLogger.get_logger(name)


def log_exception(logger: logging.Logger, message: str, exc: Exception) -> None:
    """
    Log exception với full traceback.
    
    Args:
        logger: Logger instance
        message: Mô tả lỗi
        exc: Exception object
    """
    logger.error(f"{message}: {type(exc).__name__}: {exc}", exc_info=True)


def log_translation(logger: logging.Logger, 
                    original: str, 
                    translated: str,
                    source_lang: str,
                    target_lang: str,
                    duration_ms: float) -> None:
    """
    Log một lần dịch thành công.
    
    Args:
        logger: Logger instance
        original: Text gốc
        translated: Text đã dịch
        source_lang: Ngôn ngữ nguồn
        target_lang: Ngôn ngữ đích
        duration_ms: Thời gian dịch (ms)
    """
    # Truncate text dài
    orig_display = original[:50] + "..." if len(original) > 50 else original
    trans_display = translated[:50] + "..." if len(translated) > 50 else translated
    
    logger.info(
        f"Translation: '{orig_display}' -> '{trans_display}' "
        f"({source_lang}->{target_lang}) [{duration_ms:.0f}ms]"
    )


# Test
if __name__ == "__main__":
    logger = get_logger("Test")
    
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    
    try:
        raise ValueError("Test exception")
    except Exception as e:
        log_exception(logger, "Test error", e)
    
    log_translation(logger, "Hello world", "Xin chào thế giới", "en", "vi", 150.5)
    
    print(f"\nLog file: {AppLogger.get_log_file_path()}")
