"""
Translation Controller
======================
Controller điều phối giữa các services và UI.
Đóng vai trò trung gian trong kiến trúc MVC.

Responsibilities:
- Lắng nghe events từ HotkeyService
- Gọi TextExtractorService để lấy text
- Gọi TranslatorService để dịch
- Cập nhật HistoryRepository
- Điều khiển PopupWindow
"""

import sys
import os
import time
from typing import Optional
import pyperclip

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.event_bus import EventBus, Event, EventType
from core.config import Config
from core.logger import get_logger, log_exception, log_translation
from models.translate_result import TranslateResult
from services.translator import TranslatorFactory, ITranslator
from services.text_extractor_service import TextExtractorService
from services.audio_service import AudioService
from repositories.history_repository import HistoryRepository


class TranslationController:
    """
    Controller điều phối quá trình dịch.
    
    Flow:
    1. Nhận event HOTKEY_PRESSED
    2. Lấy text từ TextExtractorService
    3. Dịch bằng TranslatorService
    4. Lưu vào HistoryRepository
    5. Publish TRANSLATION_COMPLETE để UI hiển thị
    
    Usage:
        controller = TranslationController()
        controller.start()
        # ...
        controller.stop()
    """
    
    def __init__(self):
        """Khởi tạo controller và các dependencies."""
        self._logger = get_logger("Controller")
        self._config = Config()
        self._event_bus = EventBus()
        
        # Khởi tạo services
        self._text_extractor = TextExtractorService()
        self._audio_service = AudioService()
        self._history_repo = HistoryRepository()
        
        # Khởi tạo translator
        provider = self._config.get("translator_provider", "googletrans")
        try:
            self._translator = TranslatorFactory.create(provider)
            self._logger.info(f"Translator initialized: {provider}")
        except Exception as e:
            log_exception(self._logger, "Failed to create translator", e)
            self._translator = None
        
        self._is_enabled = True
        self._popup = None  # Sẽ được set từ bên ngoài
    
    def set_popup(self, popup) -> None:
        """
        Set popup window để hiển thị kết quả.
        
        Args:
            popup: PopupWindow instance
        """
        self._popup = popup
        
        # Kết nối popup signals
        if popup:
            popup.audio_requested.connect(self._on_audio_requested)
            popup.copy_requested.connect(self._on_copy_requested)
            popup.favorite_requested.connect(self._on_favorite_requested)
    
    def start(self) -> None:
        """Bắt đầu lắng nghe events."""
        self._event_bus.subscribe(EventType.HOTKEY_PRESSED, self._on_hotkey_pressed)
        self._logger.info("Controller started, listening for hotkey events")
    
    def stop(self) -> None:
        """Dừng lắng nghe events."""
        self._event_bus.unsubscribe(EventType.HOTKEY_PRESSED, self._on_hotkey_pressed)
        self._logger.info("Controller stopped")
    
    def set_enabled(self, enabled: bool) -> None:
        """Bật/tắt controller."""
        self._is_enabled = enabled
        self._logger.info(f"Controller {'enabled' if enabled else 'disabled'}")
    
    def _on_hotkey_pressed(self, event: Event) -> None:
        """
        Handler khi hotkey được nhấn.
        Đây là điểm khởi đầu của flow dịch.
        """
        if not self._is_enabled:
            self._logger.debug("Hotkey pressed but controller is disabled")
            return
        
        self._logger.debug("Hotkey activated, starting translation flow")
        start_time = time.time()
        
        # Publish event bắt đầu dịch
        self._event_bus.publish(Event(
            event_type=EventType.TRANSLATION_STARTED,
            source="TranslationController"
        ))
        
        # Lấy text
        text = self._get_text_to_translate()
        if not text:
            self._logger.debug("No text selected to translate")
            return
        
        self._logger.debug(f"Text to translate: '{text[:50]}...' ({len(text)} chars)")
        
        # Dịch
        result = self._translate(text)
        if not result:
            return
        
        # Tính thời gian
        duration_ms = (time.time() - start_time) * 1000
        
        # Log kết quả
        if result.is_successful:
            log_translation(
                self._logger,
                result.original_text,
                result.translated_text,
                result.source_lang,
                result.target_lang,
                duration_ms
            )
            # Lưu lịch sử
            self._history_repo.save_from_result(result)
        else:
            self._logger.warning(f"Translation failed: {result.error_message}")
        
        # Hiển thị popup
        self._show_result(result)
        
        # Publish event hoàn thành
        self._event_bus.publish(Event(
            event_type=EventType.TRANSLATION_COMPLETE,
            data=result,
            source="TranslationController"
        ))
    
    def _get_text_to_translate(self) -> Optional[str]:
        """Lấy text cần dịch từ màn hình."""
        try:
            # Ưu tiên lấy text đang được bôi đen
            text = self._text_extractor.get_selected_text()
            
            if text:
                # Clean text
                text = text.strip()
                # Giới hạn độ dài
                if len(text) > 500:
                    text = text[:500]
                    self._logger.debug("Text truncated to 500 characters")
                return text
            
            return None
            
        except Exception as e:
            log_exception(self._logger, "Error extracting text", e)
            return None
    
    def _translate(self, text: str) -> Optional[TranslateResult]:
        """Thực hiện dịch text."""
        if not self._translator:
            self._logger.error("Translator not available")
            return TranslateResult.error(
                original_text=text,
                error_message="Translator not available"
            )
        
        try:
            source_lang = self._config.get("source_language", "auto")
            target_lang = self._config.get("target_language", "vi")
            
            result = self._translator.translate(text, source_lang, target_lang)
            return result
            
        except Exception as e:
            log_exception(self._logger, "Translation error", e)
            return TranslateResult.error(
                original_text=text,
                error_message=str(e)
            )
    
    def _show_result(self, result: TranslateResult) -> None:
        """Hiển thị kết quả dịch trong popup."""
        if self._popup:
            self._popup.show_result(result)
            self._popup.show_at_cursor()
            
            # Auto play audio nếu được bật
            if (self._config.get("audio_auto_play", False) 
                and result.is_successful):
                self._on_audio_requested(result.original_text, result.source_lang)
    
    def _on_audio_requested(self, text: str, lang: str) -> None:
        """Handle yêu cầu phát âm từ popup."""
        self._logger.debug(f"Audio requested: '{text[:30]}...' ({lang})")
        if self._audio_service.is_available():
            try:
                self._audio_service.play(text, lang)
            except Exception as e:
                log_exception(self._logger, "Audio playback error", e)
    
    def _on_copy_requested(self, text: str) -> None:
        """Handle yêu cầu copy từ popup."""
        try:
            pyperclip.copy(text)
            self._logger.debug(f"Copied to clipboard: '{text[:30]}...'")
        except Exception as e:
            log_exception(self._logger, "Error copying to clipboard", e)
    
    def _on_favorite_requested(self) -> None:
        """Handle yêu cầu thêm vào yêu thích."""
        self._logger.debug("Favorite requested")
        # TODO: Implement toggle favorite
        pass
    
    def translate_text(self, text: str) -> TranslateResult:
        """
        API để dịch text trực tiếp (không qua hotkey).
        
        Args:
            text: Text cần dịch
            
        Returns:
            TranslateResult
        """
        self._logger.info(f"Direct translation request: '{text[:30]}...'")
        start_time = time.time()
        
        result = self._translate(text)
        duration_ms = (time.time() - start_time) * 1000
        
        if result and result.is_successful:
            log_translation(
                self._logger,
                result.original_text,
                result.translated_text,
                result.source_lang,
                result.target_lang,
                duration_ms
            )
            self._history_repo.save_from_result(result)
        
        return result
