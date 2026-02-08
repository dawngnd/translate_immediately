"""
Translator Factory - Factory Pattern
=====================================
Tạo translator instance dựa trên config.

Factory Pattern:
- Che giấu logic khởi tạo object phức tạp
- Cho phép thay đổi implementation mà không sửa code sử dụng
- Dễ dàng thêm translator mới

Usage:
    translator = TranslatorFactory.create("googletrans")
    result = translator.translate("hello")
"""

from typing import Dict, Type, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from .base import ITranslator
from core.exceptions import TranslatorNotFoundError


class TranslatorFactory:
    """
    Factory class tạo translator instances.
    
    Để thêm translator mới:
    1. Tạo class implement ITranslator
    2. Gọi TranslatorFactory.register("provider_code", YourTranslatorClass)
    """
    
    # Registry lưu mapping: provider_code -> TranslatorClass
    _registry: Dict[str, Type[ITranslator]] = {}
    
    # Cache instances đã tạo (để reuse)
    _instances: Dict[str, ITranslator] = {}
    
    @classmethod
    def register(cls, provider_code: str, translator_class: Type[ITranslator]) -> None:
        """
        Đăng ký một translator class.
        
        Args:
            provider_code: Mã định danh (vd: "googletrans")
            translator_class: Class của translator
            
        Example:
            TranslatorFactory.register("deepl", DeepLTranslator)
        """
        cls._registry[provider_code] = translator_class
    
    @classmethod
    def create(cls, provider_code: str, use_cache: bool = True, **kwargs) -> ITranslator:
        """
        Tạo hoặc lấy translator instance.
        
        Args:
            provider_code: Mã của translator cần tạo
            use_cache: Sử dụng instance đã cache (default: True)
            **kwargs: Các tham số bổ sung (vd: api_key)
            
        Returns:
            ITranslator instance
            
        Raises:
            TranslatorNotFoundError: Nếu provider_code không được đăng ký
            
        Example:
            translator = TranslatorFactory.create("googletrans")
            # hoặc với API key
            translator = TranslatorFactory.create("google_cloud", api_key="xxx")
        """
        # Kiểm tra provider có được đăng ký không
        if provider_code not in cls._registry:
            available = list(cls._registry.keys())
            raise TranslatorNotFoundError(
                f"Translator '{provider_code}' not found. "
                f"Available translators: {available}"
            )
        
        # Trả về instance đã cache nếu có
        if use_cache and provider_code in cls._instances:
            return cls._instances[provider_code]
        
        # Tạo instance mới
        translator_class = cls._registry[provider_code]
        instance = translator_class(**kwargs)
        
        # Cache instance
        if use_cache:
            cls._instances[provider_code] = instance
        
        return instance
    
    @classmethod
    def get_available_providers(cls) -> list:
        """Lấy danh sách các provider đã đăng ký."""
        return list(cls._registry.keys())
    
    @classmethod
    def clear_cache(cls) -> None:
        """Xóa cache instances."""
        cls._instances.clear()


# === Đăng ký các translators ===
# Import và đăng ký GoogleTranslator
try:
    from .google_translator import GoogleTranslator
    TranslatorFactory.register("googletrans", GoogleTranslator)
except ImportError:
    pass

# Bạn có thể thêm translator khác ở đây:
# from .google_cloud_translator import GoogleCloudTranslator
# TranslatorFactory.register("google_cloud", GoogleCloudTranslator)
#
# from .deepl_translator import DeepLTranslator
# TranslatorFactory.register("deepl", DeepLTranslator)
