"""
Hotkey Service
==============
Lắng nghe global hotkey (Ctrl+Alt) để kích hoạt dịch.
Sử dụng thư viện pynput cho cross-platform support.
"""

from typing import Set, Callable, Optional
from threading import Thread
from pynput import keyboard
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from core.event_bus import EventBus, Event, EventType
from core.config import Config


class HotkeyService:
    """
    Service lắng nghe global hotkey.
    
    Khi user nhấn Ctrl+Alt và di chuột, service sẽ publish event
    để trigger translation.
    
    Usage:
        service = HotkeyService()
        service.start()
        # ...
        service.stop()
    """
    
    def __init__(self):
        """Khởi tạo HotkeyService."""
        self._config = Config()
        self._event_bus = EventBus()
        self._listener: Optional[keyboard.Listener] = None
        self._pressed_keys: Set[keyboard.Key] = set()
        self._is_running = False
        self._hotkey_active = False
        
        # Callback khi hotkey được kích hoạt
        self._on_hotkey_callback: Optional[Callable] = None
    
    def _get_modifier_keys(self) -> Set[keyboard.Key]:
        """Lấy danh sách phím modifier từ config."""
        modifiers = self._config.get("hotkey_modifiers", ["ctrl", "alt"])
        key_map = {
            "ctrl": keyboard.Key.ctrl_l,
            "alt": keyboard.Key.alt_l,
            "shift": keyboard.Key.shift_l,
            "cmd": keyboard.Key.cmd,  # macOS
        }
        return {key_map.get(m, keyboard.Key.ctrl_l) for m in modifiers if m in key_map}
    
    def _on_press(self, key: keyboard.Key) -> None:
        """
        Handler khi một phím được nhấn.
        
        Kiểm tra nếu tất cả modifier keys đã được nhấn → kích hoạt hotkey.
        """
        # Normalize key (ctrl_l, ctrl_r -> ctrl_l)
        if hasattr(key, 'name'):
            if 'ctrl' in key.name:
                key = keyboard.Key.ctrl_l
            elif 'alt' in key.name:
                key = keyboard.Key.alt_l
            elif 'shift' in key.name:
                key = keyboard.Key.shift_l
        
        self._pressed_keys.add(key)
        
        # Kiểm tra tất cả modifier keys đã được nhấn chưa
        required_modifiers = self._get_modifier_keys()
        if required_modifiers.issubset(self._pressed_keys):
            if not self._hotkey_active:
                self._hotkey_active = True
                self._on_hotkey_activated()
    
    def _on_release(self, key: keyboard.Key) -> None:
        """Handler khi một phím được thả."""
        # Normalize key
        if hasattr(key, 'name'):
            if 'ctrl' in key.name:
                key = keyboard.Key.ctrl_l
            elif 'alt' in key.name:
                key = keyboard.Key.alt_l
            elif 'shift' in key.name:
                key = keyboard.Key.shift_l
        
        self._pressed_keys.discard(key)
        
        # Kiểm tra nếu hotkey không còn active
        required_modifiers = self._get_modifier_keys()
        if not required_modifiers.issubset(self._pressed_keys):
            if self._hotkey_active:
                self._hotkey_active = False
                self._on_hotkey_deactivated()
    
    def _on_hotkey_activated(self) -> None:
        """Được gọi khi hotkey được kích hoạt."""
        # Publish event
        self._event_bus.publish(Event(
            event_type=EventType.HOTKEY_PRESSED,
            source="HotkeyService"
        ))
        
        # Gọi callback nếu có
        if self._on_hotkey_callback:
            self._on_hotkey_callback()
    
    def _on_hotkey_deactivated(self) -> None:
        """Được gọi khi hotkey được thả."""
        self._event_bus.publish(Event(
            event_type=EventType.HOTKEY_RELEASED,
            source="HotkeyService"
        ))
    
    def set_callback(self, callback: Callable) -> None:
        """
        Đặt callback function khi hotkey được kích hoạt.
        
        Args:
            callback: Function sẽ được gọi (không có tham số)
        """
        self._on_hotkey_callback = callback
    
    def is_hotkey_active(self) -> bool:
        """Kiểm tra hotkey có đang được nhấn không."""
        return self._hotkey_active
    
    def start(self) -> None:
        """Bắt đầu lắng nghe hotkey."""
        if self._is_running:
            return
        
        if not self._config.get("hotkey_enabled", True):
            print("Hotkey is disabled in config")
            return
        
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self._listener.start()
        self._is_running = True
        print(f"HotkeyService started. Hotkey: {self._config.get('hotkey_modifiers')}")
    
    def stop(self) -> None:
        """Dừng lắng nghe hotkey."""
        if self._listener:
            self._listener.stop()
            self._listener = None
        self._is_running = False
        self._pressed_keys.clear()
        self._hotkey_active = False
        print("HotkeyService stopped")
    
    def is_running(self) -> bool:
        """Kiểm tra service có đang chạy không."""
        return self._is_running
