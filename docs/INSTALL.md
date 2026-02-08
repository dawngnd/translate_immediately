# 📖 Hướng dẫn cài đặt Translate Immediately

## Yêu cầu hệ thống

### Python
- Python 3.8 trở lên
- pip (Python package manager)

### Linux (Ubuntu/Debian)
```bash
# Cài đặt system dependencies
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv
sudo apt-get install -y xdotool xclip
sudo apt-get install -y libxcb-cursor0 libxcb-xinerama0
```

### Windows
- Chỉ cần cài đặt Python từ [python.org](https://www.python.org/downloads/)

---

## Cài đặt nhanh (Linux)

```bash
cd translate_immediately/desktop_app

# Chạy script cài đặt
chmod +x setup.sh
./setup.sh
```

---

## Cài đặt thủ công

### 1. Tạo Virtual Environment
```bash
cd translate_immediately/desktop_app
python3 -m venv venv
```

### 2. Activate Virtual Environment

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```cmd
venv\Scripts\activate
```

### 3. Cài đặt Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Chạy ứng dụng

```bash
# Đảm bảo đã activate venv
source venv/bin/activate  # Linux
# hoặc: venv\Scripts\activate  # Windows

# Chạy
python main.py
```

---

## Hướng dẫn sử dụng

1. **Dịch từ/cụm từ:**
   - Bôi đen (select) văn bản bạn muốn dịch
   - Nhấn giữ `Ctrl + Alt`
   - Popup sẽ hiện kết quả dịch

2. **Popup dịch:**
   - 🔊 Phát âm
   - 📋 Sao chép bản dịch
   - ⭐ Thêm vào yêu thích
   - ESC hoặc ✕ để đóng
   - Có thể kéo thả di chuyển popup

3. **System Tray:**
   - Click phải vào icon để xem menu
   - Double-click để bật/tắt
   - Thoát ứng dụng từ menu

---

## Cấu trúc thư mục

```
desktop_app/
├── main.py              # Entry point
├── requirements.txt     # Python dependencies
├── setup.sh            # Linux setup script
│
├── core/               # Core components
│   ├── config.py       # Cấu hình (Singleton)
│   ├── event_bus.py    # Event system (Observer)
│   └── exceptions.py   # Custom exceptions
│
├── models/             # Data models
│   ├── translate_result.py
│   ├── history_entry.py
│   └── language.py
│
├── services/           # Business logic
│   ├── translator/     # Translation (Strategy)
│   │   ├── base.py     # ITranslator interface
│   │   ├── google_translator.py
│   │   └── factory.py  # TranslatorFactory
│   ├── hotkey_service.py
│   ├── text_extractor_service.py
│   └── audio_service.py
│
├── repositories/       # Data access
│   └── history_repository.py
│
├── controllers/        # MVC Controllers
│   └── translation_controller.py
│
└── ui/                 # PyQt6 UI
    ├── popup_window.py
    └── system_tray.py
```

---

## Troubleshooting

### "xdotool not found"
```bash
sudo apt-get install xdotool
```

### "PyQt6 import error"
```bash
sudo apt-get install libxcb-cursor0 libxcb-xinerama0
```

### "googletrans error - Too many requests"
- Đợi vài phút và thử lại
- Trong tương lai có thể chuyển sang Google Cloud API

---

## Thay đổi cấu hình

File config được lưu tại:
- **Linux:** `~/.config/translate_immediately/config.json`
- **Windows:** `%APPDATA%\translate_immediately\config.json`

Các setting có thể thay đổi:
```json
{
  "hotkey_modifiers": ["ctrl", "alt"],
  "target_language": "vi",
  "audio_enabled": true,
  "popup_font_size": 14
}
```
