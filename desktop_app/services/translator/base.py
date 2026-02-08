"""
Translator Base Interface - Strategy Pattern
=============================================
Định nghĩa interface (abstract class) cho tất cả translator implementations.

Strategy Pattern:
- ITranslator là Strategy interface
- GoogleTranslator, GoogleCloudTranslator, DeepLTranslator là Concrete Strategies
- Cho phép swap giữa các implementations mà không thay đổi code sử dụng

Cách thêm translator mới:
1. Tạo class mới kế thừa ITranslator
2. Implement tất cả abstract methods
3. Đăng ký trong TranslatorFactory
"""

from abc import ABC, abstractmethod
from typing import List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from models.translate_result import TranslateResult
from models.language import Language


class ITranslator(ABC):
    """
    Interface cho tất cả translator implementations.
    Sử dụng abstract class vì Python không có interface keyword.
    
    Khi tạo translator mới, phải implement TẤT CẢ các methods có @abstractmethod.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Tên của translator provider.
        Ví dụ: "Google Translate", "DeepL", "Offline Dictionary"
        """
        pass
    
    @property
    @abstractmethod
    def provider_code(self) -> str:
        """
        Mã định danh của provider (dùng trong config).
        Ví dụ: "googletrans", "google_cloud", "deepl"
        """
        pass
    
    @abstractmethod
    def translate(
        self, 
        text: str, 
        source_lang: str = "auto", 
        target_lang: str = "vi"
    ) -> TranslateResult:
        """
        Dịch text từ source_lang sang target_lang.
        
        Args:
            text: Text cần dịch
            source_lang: Mã ngôn ngữ nguồn (default: "auto" - tự detect)
            target_lang: Mã ngôn ngữ đích (default: "vi" - Tiếng Việt)
            
        Returns:
            TranslateResult chứa kết quả dịch
            
        Raises:
            TranslationError: Khi có lỗi trong quá trình dịch
        """
        pass
    
    @abstractmethod
    def get_audio_url(self, text: str, lang: str) -> Optional[str]:
        """
        Lấy URL audio phát âm của text.
        
        Args:
            text: Text cần phát âm
            lang: Mã ngôn ngữ
            
        Returns:
            URL audio hoặc None nếu không hỗ trợ
        """
        pass
    
    @abstractmethod
    def get_supported_languages(self) -> List[Language]:
        """
        Lấy danh sách các ngôn ngữ được hỗ trợ.
        
        Returns:
            List các Language objects
        """
        pass
    
    def is_available(self) -> bool:
        """
        Kiểm tra translator có sẵn sàng sử dụng không.
        Default implementation trả về True.
        Override nếu cần kiểm tra API key, network, etc.
        """
        return True
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(provider={self.provider_code})"
