"""
Config Module - Singleton Pattern
=================================
Quản lý tất cả cấu hình của ứng dụng.
Sử dụng Singleton pattern để đảm bảo chỉ có 1 instance duy nhất.

Giải thích Singleton Pattern:
- Singleton đảm bảo một class chỉ có duy nhất 1 instance
- Tất cả các nơi trong code đều truy cập cùng 1 instance
- Phù hợp cho Config vì settings phải nhất quán toàn ứng dụng
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any


class Config:
    """
    Singleton class quản lý cấu hình ứng dụng.
    
    Usage:
        config = Config()  # Lấy instance (tạo mới nếu chưa có)
        hotkey = config.get("hotkey")
        config.set("target_language", "vi")
    """
    
    _instance: Optional['Config'] = None
    _initialized: bool = False
    
    # Default configuration
    DEFAULT_CONFIG: Dict[str, Any] = {
        # Hotkey settings
        "hotkey_modifiers": ["ctrl", "alt"],  # Phím modifier
        "hotkey_enabled": True,
        
        # Translation settings
        "translator_provider": "googletrans",  # googletrans | google_cloud | deepl
        "source_language": "auto",  # auto detect
        "target_language": "vi",  # Vietnamese
        
        # UI settings - Popup
        "popup_opacity": 0.95,
        "popup_font_size": 14,
        "popup_auto_hide": False,  # Tự động ẩn popup sau N giây
        "popup_auto_hide_delay": 5,  # seconds
        "popup_width": 400,  # Chiều rộng mặc định (pixels)
        "popup_height": 200,  # Chiều cao mặc định (pixels)
        "popup_min_width": 250,  # Chiều rộng tối thiểu
        "popup_min_height": 120,  # Chiều cao tối thiểu
        "popup_max_width": 800,  # Chiều rộng tối đa
        "popup_max_height": 600,  # Chiều cao tối đa
        "popup_resizable": True,  # Cho phép resize
        
        # Audio settings
        "audio_enabled": True,
        "audio_auto_play": False,  # Tự động phát âm khi dịch
        
        # History settings
        "history_enabled": True,
        "history_max_items": 1000,
        
        # API Keys (for future use)
        "google_cloud_api_key": "",
        "deepl_api_key": "",
    }
    
    def __new__(cls) -> 'Config':
        """
        Singleton pattern implementation.
        __new__ được gọi trước __init__ khi tạo object.
        Nếu đã có instance, trả về instance đó thay vì tạo mới.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """
        Khởi tạo Config.
        Chỉ chạy 1 lần dù __new__ được gọi nhiều lần.
        """
        if Config._initialized:
            return
        
        self._config: Dict[str, Any] = {}
        self._config_path: Path = self._get_config_path()
        self._load()
        Config._initialized = True
    
    def _get_config_path(self) -> Path:
        """
        Lấy đường dẫn file config.
        Linux: ~/.config/translate_immediately/config.json
        Windows: %APPDATA%/translate_immediately/config.json
        """
        if os.name == 'nt':  # Windows
            base_dir = Path(os.environ.get('APPDATA', ''))
        else:  # Linux/Mac
            base_dir = Path.home() / '.config'
        
        config_dir = base_dir / 'translate_immediately'
        config_dir.mkdir(parents=True, exist_ok=True)
        
        return config_dir / 'config.json'
    
    def _load(self) -> None:
        """Load config từ file, merge với default config."""
        if self._config_path.exists():
            try:
                with open(self._config_path, 'r', encoding='utf-8') as f:
                    saved_config = json.load(f)
                # Merge: default config + saved config (saved overrides default)
                self._config = {**self.DEFAULT_CONFIG, **saved_config}
            except (json.JSONDecodeError, IOError):
                self._config = self.DEFAULT_CONFIG.copy()
        else:
            self._config = self.DEFAULT_CONFIG.copy()
            self.save()  # Tạo file config mới
    
    def save(self) -> None:
        """Lưu config ra file."""
        try:
            with open(self._config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Lấy giá trị config theo key.
        
        Args:
            key: Tên setting
            default: Giá trị mặc định nếu key không tồn tại
            
        Returns:
            Giá trị của setting
        """
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any, auto_save: bool = True) -> None:
        """
        Đặt giá trị config.
        
        Args:
            key: Tên setting
            value: Giá trị mới
            auto_save: Tự động lưu ra file (default: True)
        """
        self._config[key] = value
        if auto_save:
            self.save()
    
    def get_all(self) -> Dict[str, Any]:
        """Lấy toàn bộ config."""
        return self._config.copy()
    
    def reset(self) -> None:
        """Reset về config mặc định."""
        self._config = self.DEFAULT_CONFIG.copy()
        self.save()
    
    @property
    def config_path(self) -> Path:
        """Đường dẫn file config."""
        return self._config_path
