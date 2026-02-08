# Build Guide - Translate Immediately

## Prerequisites

### Common
- Python 3.10+
- pip

### Linux
```bash
# Ubuntu/Debian
sudo apt-get install python3-dev python3-venv xdotool xclip libxcb-cursor0

# Fedora
sudo dnf install python3-devel xdotool xclip
```

### Windows
- Visual Studio Build Tools (for some Python packages)
- Inno Setup 6.x (optional, for creating installer)

---

## Quick Start

### Linux

```bash
cd translate_immediately/desktop_app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Build
./build.sh

# Or build with install
./build.sh --install

# Or create .deb package
./build.sh --deb
```

### Windows

```cmd
cd translate_immediately\desktop_app

REM Create virtual environment
python -m venv venv
venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt

REM Build
build.bat

REM Build with installer (requires Inno Setup)
build.bat --install
```

---

## Build Options

### Linux

| Command | Description |
|---------|-------------|
| `./build.sh` | Build standalone executable |
| `./build.sh --install` | Build and install to `/opt/translate-immediately` |
| `./build.sh --deb` | Create `.deb` package for Debian/Ubuntu |

### Windows

| Command | Description |
|---------|-------------|
| `build.bat` | Build standalone executable |
| `build.bat --install` | Build and create installer |

---

## Output

After building, files are located in:

```
desktop_app/
├── build/          # Intermediate build files
├── dist/
│   ├── TranslateImmediately/    # Standalone app folder
│   ├── translate-immediately_1.0.0_amd64.deb  # (Linux --deb)
│   └── TranslateImmediately_1.0.0_portable.zip  # (Windows)
```

---

## Installation

### Linux (from .deb)
```bash
sudo dpkg -i dist/translate-immediately_1.0.0_amd64.deb
# Fix dependencies if needed
sudo apt-get install -f
```

### Linux (manual)
```bash
sudo cp -r dist/TranslateImmediately /opt/translate-immediately
sudo ln -sf /opt/translate-immediately/TranslateImmediately /usr/local/bin/translate-immediately
```

### Windows
Run the setup executable or extract the portable ZIP.

---

## Uninstallation

### Linux (.deb)
```bash
sudo apt remove translate-immediately
```

### Linux (manual)
```bash
sudo rm -rf /opt/translate-immediately
sudo rm /usr/local/bin/translate-immediately
sudo rm /usr/share/applications/translate-immediately.desktop
```

### Windows
Use "Add or Remove Programs" or delete the installation folder.

---

## Troubleshooting

### Build fails with missing module
```bash
pip install <missing-module>
```

### Linux: Application doesn't start
```bash
# Check log
cat ~/.local/share/translate_immediately/logs/app_*.log

# Run from terminal for debug
/opt/translate-immediately/TranslateImmediately
```

### Windows: DLL not found
Make sure Visual C++ Redistributable is installed.

---

## Development Build

For development without building:
```bash
source venv/bin/activate
python main.py
```
