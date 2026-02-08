"""
Audio Service
=============
Phát âm audio từ Google TTS.
Sử dụng gTTS để tạo audio và pygame để phát.
"""

import os
import tempfile
import hashlib
from pathlib import Path
from typing import Optional
from threading import Thread
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.config import Config
from core.exceptions import AudioError

# Try to import audio libraries
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class AudioService:
    """
    Service phát âm audio.
    
    Features:
    - Tải audio từ Google TTS
    - Cache audio đã tải để sử dụng lại
    - Phát audio không blocking UI
    
    Usage:
        service = AudioService()
        service.play("hello", "en")  # Phát âm "hello" bằng tiếng Anh
    """
    
    def __init__(self):
        """Khởi tạo AudioService."""
        self._config = Config()
        self._cache_dir = self._get_cache_dir()
        self._is_playing = False
        
        # Khởi tạo pygame mixer
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init()
            except Exception:
                pass
    
    def _get_cache_dir(self) -> Path:
        """Lấy thư mục cache audio."""
        if os.name == 'nt':  # Windows
            base = Path(os.environ.get('APPDATA', ''))
        else:  # Linux/Mac
            base = Path.home() / '.cache'
        
        cache_dir = base / 'translate_immediately' / 'audio'
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir
    
    def _get_cache_path(self, text: str, lang: str) -> Path:
        """
        Lấy đường dẫn cache file cho text + lang.
        Sử dụng hash để tránh tên file quá dài.
        """
        # Tạo hash từ text + lang
        key = f"{text}_{lang}"
        hash_str = hashlib.md5(key.encode()).hexdigest()[:12]
        return self._cache_dir / f"{hash_str}.mp3"
    
    def _download_audio(self, text: str, lang: str) -> Optional[Path]:
        """
        Tải audio từ Google TTS.
        
        Args:
            text: Text cần phát âm
            lang: Mã ngôn ngữ
            
        Returns:
            Path đến file audio, hoặc None nếu thất bại
        """
        if not GTTS_AVAILABLE:
            raise AudioError("gTTS library not available. Install: pip install gtts")
        
        cache_path = self._get_cache_path(text, lang)
        
        # Kiểm tra cache
        if cache_path.exists():
            return cache_path
        
        try:
            # Tạo audio bằng gTTS
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(str(cache_path))
            return cache_path
        except Exception as e:
            raise AudioError(f"Failed to download audio: {e}")
    
    def play(self, text: str, lang: str = "en", blocking: bool = False) -> None:
        """
        Phát âm text.
        
        Args:
            text: Text cần phát âm
            lang: Mã ngôn ngữ (default: "en")
            blocking: Nếu True, đợi phát xong. Nếu False, phát background.
        """
        if not self._config.get("audio_enabled", True):
            return
        
        if not PYGAME_AVAILABLE:
            raise AudioError("pygame library not available. Install: pip install pygame")
        
        def _play():
            try:
                self._is_playing = True
                
                # Tải audio
                audio_path = self._download_audio(text, lang)
                if not audio_path:
                    return
                
                # Phát audio
                pygame.mixer.music.load(str(audio_path))
                pygame.mixer.music.play()
                
                # Đợi phát xong
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)
                    
            except Exception as e:
                print(f"Error playing audio: {e}")
            finally:
                self._is_playing = False
        
        if blocking:
            _play()
        else:
            Thread(target=_play, daemon=True).start()
    
    def stop(self) -> None:
        """Dừng phát audio."""
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass
        self._is_playing = False
    
    def is_playing(self) -> bool:
        """Kiểm tra đang phát audio không."""
        return self._is_playing
    
    def clear_cache(self) -> None:
        """Xóa tất cả audio đã cache."""
        try:
            for file in self._cache_dir.glob("*.mp3"):
                file.unlink()
        except Exception as e:
            print(f"Error clearing audio cache: {e}")
    
    def is_available(self) -> bool:
        """Kiểm tra service có sẵn sàng không."""
        return GTTS_AVAILABLE and PYGAME_AVAILABLE
