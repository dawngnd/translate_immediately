"""
Text Extractor Service
======================
Lấy text tại vị trí con trỏ chuột hoặc text đang được bôi đen.

Hỗ trợ:
- Linux: Sử dụng xdotool và xclip
- Windows: Sử dụng pyperclip và pyautogui

Lưu ý: Đây là tính năng phức tạp nhất, có thể không hoạt động
với tất cả ứng dụng (đặc biệt là các ứng dụng không hỗ trợ accessibility).
"""

import subprocess
import platform
import time
from typing import Optional, Tuple
import pyperclip
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.exceptions import TextExtractionError


class TextExtractorService:
    """
    Service lấy text từ vị trí chuột hoặc selection.
    
    Chiến lược:
    1. Ưu tiên lấy text đang được bôi đen (selected)
    2. Nếu không có selection, thử simulate double-click để select word
    3. Copy selected text vào clipboard và đọc
    
    Usage:
        extractor = TextExtractorService()
        text = extractor.get_selected_text()
        # hoặc
        text = extractor.get_word_at_cursor()
    """
    
    def __init__(self):
        """Khởi tạo TextExtractorService."""
        self._os = platform.system().lower()
        self._original_clipboard: Optional[str] = None
    
    def _save_clipboard(self) -> None:
        """Lưu nội dung clipboard hiện tại."""
        try:
            self._original_clipboard = pyperclip.paste()
        except Exception:
            self._original_clipboard = None
    
    def _restore_clipboard(self) -> None:
        """Khôi phục clipboard về nội dung ban đầu."""
        if self._original_clipboard is not None:
            try:
                pyperclip.copy(self._original_clipboard)
            except Exception:
                pass
    
    def get_mouse_position(self) -> Tuple[int, int]:
        """
        Lấy vị trí hiện tại của con trỏ chuột.
        
        Returns:
            Tuple (x, y) tọa độ chuột
        """
        if self._os == "linux":
            try:
                result = subprocess.run(
                    ["xdotool", "getmouselocation"],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                # Output format: x:123 y:456 screen:0 window:12345
                parts = result.stdout.strip().split()
                x = int(parts[0].split(":")[1])
                y = int(parts[1].split(":")[1])
                return (x, y)
            except Exception as e:
                raise TextExtractionError(f"Failed to get mouse position: {e}")
        
        elif self._os == "windows":
            try:
                import ctypes
                
                class POINT(ctypes.Structure):
                    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
                
                pt = POINT()
                ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
                return (pt.x, pt.y)
            except Exception as e:
                raise TextExtractionError(f"Failed to get mouse position: {e}")
        
        else:
            raise TextExtractionError(f"Unsupported OS: {self._os}")
    
    def get_selected_text(self) -> Optional[str]:
        """
        Lấy text đang được bôi đen (selection).
        
        Returns:
            Text đang được select, hoặc None nếu không có
        """
        self._save_clipboard()
        
        try:
            if self._os == "linux":
                # Linux: Lấy từ PRIMARY selection (text được bôi đen)
                try:
                    result = subprocess.run(
                        ["xclip", "-selection", "primary", "-o"],
                        capture_output=True,
                        text=True,
                        timeout=2
                    )
                    text = result.stdout.strip()
                    if text:
                        return text
                except Exception:
                    pass
                
                # Fallback: Simulate Ctrl+C
                return self._copy_selection()
            
            elif self._os == "windows":
                return self._copy_selection()
            
            else:
                return None
                
        finally:
            self._restore_clipboard()
    
    def _copy_selection(self) -> Optional[str]:
        """
        Simulate Ctrl+C để copy selection vào clipboard.
        
        Returns:
            Text đã copy, hoặc None
        """
        # Clear clipboard trước
        pyperclip.copy("")
        
        if self._os == "linux":
            try:
                subprocess.run(
                    ["xdotool", "key", "--clearmodifiers", "ctrl+c"],
                    timeout=2
                )
            except Exception:
                return None
        
        elif self._os == "windows":
            try:
                import ctypes
                
                # Simulate Ctrl+C
                ctypes.windll.user32.keybd_event(0x11, 0, 0, 0)  # Ctrl down
                ctypes.windll.user32.keybd_event(0x43, 0, 0, 0)  # C down
                ctypes.windll.user32.keybd_event(0x43, 0, 2, 0)  # C up
                ctypes.windll.user32.keybd_event(0x11, 0, 2, 0)  # Ctrl up
            except Exception:
                return None
        
        # Đợi clipboard được cập nhật
        time.sleep(0.1)
        
        try:
            text = pyperclip.paste()
            return text.strip() if text else None
        except Exception:
            return None
    
    def get_word_at_cursor(self) -> Optional[str]:
        """
        Lấy từ tại vị trí con trỏ chuột.
        Thực hiện bằng cách double-click để select word, sau đó copy.
        
        Returns:
            Từ tại vị trí chuột, hoặc None
        """
        self._save_clipboard()
        
        try:
            # Double-click để select word
            if self._os == "linux":
                try:
                    subprocess.run(
                        ["xdotool", "click", "--clearmodifiers", "1", "1"],
                        timeout=2
                    )
                except Exception as e:
                    raise TextExtractionError(f"Failed to double-click: {e}")
            
            elif self._os == "windows":
                try:
                    import ctypes
                    
                    # Double-click
                    x, y = self.get_mouse_position()
                    ctypes.windll.user32.SetCursorPos(x, y)
                    ctypes.windll.user32.mouse_event(0x0002, 0, 0, 0, 0)  # Left down
                    ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)  # Left up
                    ctypes.windll.user32.mouse_event(0x0002, 0, 0, 0, 0)  # Left down
                    ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)  # Left up
                except Exception as e:
                    raise TextExtractionError(f"Failed to double-click: {e}")
            
            time.sleep(0.1)
            
            # Copy selection
            return self._copy_selection()
            
        finally:
            self._restore_clipboard()
    
    def is_available(self) -> bool:
        """Kiểm tra service có sẵn sàng không."""
        if self._os == "linux":
            # Kiểm tra xdotool và xclip
            try:
                subprocess.run(["which", "xdotool"], capture_output=True, check=True)
                subprocess.run(["which", "xclip"], capture_output=True, check=True)
                return True
            except Exception:
                return False
        
        elif self._os == "windows":
            return True
        
        return False
