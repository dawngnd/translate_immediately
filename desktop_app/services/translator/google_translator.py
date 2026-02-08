"""
Google Translator Implementation
=================================
Sử dụng thư viện googletrans (không chính thức, miễn phí).

Lưu ý:
- Thư viện này có thể bị block nếu sử dụng quá nhiều
- Nếu gặp lỗi, có thể chuyển sang Google Cloud API (phiên bản trả phí)
"""

from typing import List, Optional
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from .base import ITranslator
from models.translate_result import TranslateResult
from models.language import Language
from core.exceptions import TranslationError

# Import googletrans (được cài từ requirements.txt)
try:
    from googletrans import Translator, LANGUAGES
    GOOGLETRANS_AVAILABLE = True
except ImportError:
    GOOGLETRANS_AVAILABLE = False
    Translator = None
    LANGUAGES = {}


class GoogleTranslator(ITranslator):
    """
    Translator implementation sử dụng thư viện googletrans.
    
    Đây là Concrete Strategy trong Strategy Pattern.
    
    Usage:
        translator = GoogleTranslator()
        result = translator.translate("hello", target_lang="vi")
        print(result.translated_text)  # "xin chào"
    """
    
    def __init__(self):
        """Khởi tạo Google Translator."""
        if not GOOGLETRANS_AVAILABLE:
            raise ImportError(
                "googletrans library not found. "
                "Please install: pip install googletrans==4.0.0-rc1"
            )
        
        self._translator = Translator()
        self._languages_cache: Optional[List[Language]] = None
    
    @property
    def name(self) -> str:
        return "Google Translate (Free)"
    
    @property
    def provider_code(self) -> str:
        return "googletrans"
    
    def translate(
        self, 
        text: str, 
        source_lang: str = "auto", 
        target_lang: str = "vi"
    ) -> TranslateResult:
        """
        Dịch text sử dụng Google Translate.
        
        Args:
            text: Text cần dịch
            source_lang: Ngôn ngữ nguồn ("auto" để tự detect)
            target_lang: Ngôn ngữ đích
            
        Returns:
            TranslateResult với kết quả dịch
        """
        if not text or not text.strip():
            return TranslateResult.error(
                original_text=text,
                error_message="Empty text",
                provider=self.provider_code
            )
        
        try:
            # Thực hiện dịch
            result = self._translator.translate(
                text.strip(),
                src=source_lang if source_lang != "auto" else "auto",
                dest=target_lang
            )
            
            # Lấy tên ngôn ngữ
            source_lang_name = LANGUAGES.get(result.src, result.src)
            target_lang_name = LANGUAGES.get(result.dest, result.dest)
            
            # Lấy phiên âm (nếu có)
            pronunciation = None
            if hasattr(result, 'pronunciation') and result.pronunciation:
                pronunciation = result.pronunciation
            
            # Tạo audio URL cho Google TTS
            audio_url = self.get_audio_url(text, result.src)
            
            return TranslateResult(
                original_text=text,
                translated_text=result.text,
                source_lang=result.src,
                target_lang=result.dest,
                source_lang_name=source_lang_name.title(),
                target_lang_name=target_lang_name.title(),
                pronunciation=pronunciation,
                audio_url=audio_url,
                provider=self.provider_code,
                timestamp=datetime.now(),
                is_successful=True
            )
            
        except Exception as e:
            error_message = str(e)
            
            # Xử lý một số lỗi phổ biến
            if "TooManyRequests" in error_message:
                error_message = "Too many requests. Please wait and try again."
            elif "ConnectionError" in error_message:
                error_message = "Network error. Please check your internet connection."
            
            return TranslateResult.error(
                original_text=text,
                error_message=error_message,
                source_lang=source_lang,
                target_lang=target_lang,
                provider=self.provider_code
            )
    
    def get_audio_url(self, text: str, lang: str) -> Optional[str]:
        """
        Tạo URL audio phát âm từ Google TTS.
        
        Lưu ý: URL này có thể không hoạt động trực tiếp do CORS.
        Trong thực tế, ta sẽ dùng gTTS library để tải audio.
        """
        if not text:
            return None
        
        # Google TTS URL (có thể cần encode)
        from urllib.parse import quote
        encoded_text = quote(text[:200])  # Giới hạn 200 ký tự
        return f"https://translate.google.com/translate_tts?ie=UTF-8&q={encoded_text}&tl={lang}&client=tw-ob"
    
    def get_supported_languages(self) -> List[Language]:
        """Lấy danh sách ngôn ngữ được hỗ trợ."""
        if self._languages_cache is not None:
            return self._languages_cache
        
        languages = [Language("auto", "Auto Detect", "Tự động")]
        
        for code, name in LANGUAGES.items():
            languages.append(Language(code=code, name=name.title()))
        
        # Sort theo tên
        languages[1:] = sorted(languages[1:], key=lambda x: x.name)
        
        self._languages_cache = languages
        return languages
    
    def is_available(self) -> bool:
        """Kiểm tra googletrans có sẵn sàng không."""
        return GOOGLETRANS_AVAILABLE
