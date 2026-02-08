# Translate Immediately 🌐

Instant text translation with hotkeys for Linux and Windows.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows-lightgrey.svg)

## ✨ Features

- 🔥 **Instant Translation** - Press `Ctrl+Alt` and hover over any text to translate
- 🎯 **Auto Language Detection** - Automatically detects source language
- 🔊 **Audio Pronunciation** - Listen to pronunciation with TTS
- 📜 **Translation History** - Save and search your translation history
- ⭐ **Favorites** - Mark important translations for quick access
- 🎨 **Clean UI** - Modern, resizable popup with dark mode support
- 🖥️ **System Tray** - Runs quietly in the background

## 📦 Installation

### Linux (Debian/Ubuntu)

Download the `.deb` package from [Releases](../../releases):

```bash
sudo dpkg -i translate-immediately_1.0.0_amd64.deb
sudo apt-get install -f  # Fix dependencies if needed
```

### Linux (Portable)

Download and extract `TranslateImmediately_1.0.0_linux_amd64.tar.gz`:

```bash
tar -xzf TranslateImmediately_1.0.0_linux_amd64.tar.gz
cd TranslateImmediately
./TranslateImmediately
```

### Windows

Download from [Releases](../../releases):
- **Installer**: `TranslateImmediately_Setup_1.0.0.exe`
- **Portable**: `TranslateImmediately_1.0.0_windows_portable.zip`

### From Source

```bash
git clone https://github.com/YOUR_USERNAME/translate_immediately.git
cd translate_immediately/desktop_app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux
# venv\Scripts\activate.bat  # Windows

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## 🚀 Usage

1. **Start the app** - An icon appears in your system tray
2. **Translate text** - Hold `Ctrl+Alt` and hover your mouse over any word
3. **Popup appears** - Shows translation with pronunciation option
4. **Right-click tray** - Access settings, history, and more

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+Alt` + Hover | Translate word under cursor |
| `ESC` | Close popup |
| `Ctrl+C` | Copy translation |

## ⚙️ Configuration

Settings are stored in:
- **Linux**: `~/.config/translate_immediately/config.json`
- **Windows**: `%APPDATA%\translate_immediately\config.json`

### Available Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `source_language` | Source language | `auto` |
| `target_language` | Target language | `vi` |
| `popup_width` | Popup width | `400` |
| `popup_height` | Popup height | `200` |
| `popup_resizable` | Allow resizing | `true` |
| `audio_enabled` | Enable TTS | `true` |

## 🏗️ Building

See [BUILD.md](desktop_app/BUILD.md) for detailed build instructions.

### Quick Build (Linux)

```bash
cd desktop_app
./build.sh           # Build standalone
./build.sh --deb     # Create .deb package
```

### Quick Build (Windows)

```cmd
cd desktop_app
build.bat            # Build standalone
```

## 📁 Project Structure

```
translate_immediately/
├── .github/workflows/   # GitHub Actions CI/CD
├── desktop_app/
│   ├── core/            # Config, event bus, logger
│   ├── models/          # Data models
│   ├── services/        # Translation, hotkey, TTS
│   ├── repositories/    # Data persistence
│   ├── controllers/     # Business logic
│   ├── ui/              # PyQt6 UI components
│   ├── main.py          # Entry point
│   ├── build.sh         # Linux build script
│   └── build.bat        # Windows build script
└── docs/                # Documentation
```

## 🛠️ Tech Stack

- **Python 3.10+**
- **PyQt6** - UI Framework
- **googletrans** - Translation API
- **gTTS** - Text-to-Speech
- **pynput** - Global hotkeys
- **SQLite** - History storage
- **PyInstaller** - Packaging

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [googletrans](https://github.com/ssut/py-googletrans) - Free Google Translate API
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - UI Framework
- [gTTS](https://github.com/pndurette/gTTS) - Google Text-to-Speech

---

Made with ❤️ for language learners
