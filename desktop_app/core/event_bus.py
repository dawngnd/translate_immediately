"""
EventBus Module - Observer Pattern
===================================
Hệ thống publish-subscribe cho event handling.
Cho phép các component giao tiếp với nhau mà không cần biết về nhau.

Giải thích Observer Pattern:
- Publisher: phát ra events (không cần biết ai đang lắng nghe)
- Subscriber: đăng ký lắng nghe events (không cần biết ai phát ra)
- EventBus: trung gian kết nối publisher và subscriber

Ví dụ flow:
1. HotkeyService publish "hotkey_pressed" event
2. TranslationController đã subscribe "hotkey_pressed" → nhận được event
3. TranslationController xử lý và publish "translation_complete"
4. PopupWindow đã subscribe "translation_complete" → hiển thị kết quả
"""

from typing import Callable, Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum, auto


class EventType(Enum):
    """
    Định nghĩa các loại event trong ứng dụng.
    Sử dụng Enum để tránh typo khi viết event name.
    """
    # Hotkey events
    HOTKEY_PRESSED = auto()      # Khi user nhấn hotkey
    HOTKEY_RELEASED = auto()     # Khi user thả hotkey
    
    # Translation events
    TRANSLATION_STARTED = auto()   # Bắt đầu dịch
    TRANSLATION_COMPLETE = auto()  # Dịch xong
    TRANSLATION_ERROR = auto()     # Lỗi khi dịch
    
    # History events
    HISTORY_UPDATED = auto()      # Lịch sử được cập nhật
    HISTORY_CLEARED = auto()      # Lịch sử bị xóa
    
    # UI events
    POPUP_SHOW = auto()           # Hiển thị popup
    POPUP_HIDE = auto()           # Ẩn popup
    
    # Config events
    CONFIG_CHANGED = auto()       # Config bị thay đổi


@dataclass
class Event:
    """
    Data class chứa thông tin event.
    
    Attributes:
        event_type: Loại event
        data: Dữ liệu đi kèm (tùy loại event)
        source: Nguồn phát ra event (optional)
    """
    event_type: EventType
    data: Any = None
    source: Optional[str] = None


# Type alias cho handler function
EventHandler = Callable[[Event], None]


class EventBus:
    """
    Singleton EventBus - Trung tâm quản lý events.
    
    Usage:
        # Subscribe (đăng ký lắng nghe)
        def on_translation_complete(event: Event):
            result = event.data
            print(f"Translated: {result.translated_text}")
        
        EventBus().subscribe(EventType.TRANSLATION_COMPLETE, on_translation_complete)
        
        # Publish (phát event)
        EventBus().publish(Event(
            event_type=EventType.TRANSLATION_COMPLETE,
            data=translate_result
        ))
    """
    
    _instance: Optional['EventBus'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'EventBus':
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Khởi tạo EventBus."""
        if EventBus._initialized:
            return
        
        # Dict lưu subscribers: {EventType: [handler1, handler2, ...]}
        self._subscribers: Dict[EventType, List[EventHandler]] = {}
        EventBus._initialized = True
    
    def subscribe(self, event_type: EventType, handler: EventHandler) -> None:
        """
        Đăng ký lắng nghe một loại event.
        
        Args:
            event_type: Loại event muốn lắng nghe
            handler: Function sẽ được gọi khi event xảy ra
            
        Example:
            def my_handler(event: Event):
                print(event.data)
            
            EventBus().subscribe(EventType.HOTKEY_PRESSED, my_handler)
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        
        if handler not in self._subscribers[event_type]:
            self._subscribers[event_type].append(handler)
    
    def unsubscribe(self, event_type: EventType, handler: EventHandler) -> None:
        """
        Hủy đăng ký lắng nghe event.
        
        Args:
            event_type: Loại event
            handler: Handler function cần hủy
        """
        if event_type in self._subscribers:
            try:
                self._subscribers[event_type].remove(handler)
            except ValueError:
                pass  # Handler không tồn tại, bỏ qua
    
    def publish(self, event: Event) -> None:
        """
        Phát một event đến tất cả subscribers.
        
        Args:
            event: Event object chứa thông tin
            
        Example:
            EventBus().publish(Event(
                event_type=EventType.TRANSLATION_COMPLETE,
                data=result,
                source="GoogleTranslator"
            ))
        """
        event_type = event.event_type
        
        if event_type not in self._subscribers:
            return
        
        for handler in self._subscribers[event_type]:
            try:
                handler(event)
            except Exception as e:
                # Log error nhưng không dừng việc gọi các handlers khác
                print(f"Error in event handler for {event_type}: {e}")
    
    def clear(self, event_type: Optional[EventType] = None) -> None:
        """
        Xóa tất cả subscribers.
        
        Args:
            event_type: Nếu chỉ định, chỉ xóa subscribers của event type đó.
                       Nếu None, xóa tất cả.
        """
        if event_type:
            self._subscribers[event_type] = []
        else:
            self._subscribers.clear()
    
    def get_subscriber_count(self, event_type: EventType) -> int:
        """Lấy số lượng subscribers của một event type."""
        return len(self._subscribers.get(event_type, []))
