#!/bin/bash
# ============================================
# Build Script for Translate Immediately
# ============================================
# Creates standalone executable for Linux
#
# Usage:
#   ./build.sh            # Build only
#   ./build.sh --install  # Build and install
#   ./build.sh --deb      # Create .deb package
# ============================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
APP_NAME="TranslateImmediately"
APP_ID="translate-immediately"
VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
DIST_DIR="$SCRIPT_DIR/dist"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Building $APP_NAME v$VERSION${NC}"
echo -e "${GREEN}========================================${NC}"
echo

# Check if we're in virtual environment
if [[ -z "$VIRTUAL_ENV" ]]; then
    if [[ -d "venv" ]]; then
        echo -e "${YELLOW}Activating virtual environment...${NC}"
        source venv/bin/activate
    else
        echo -e "${RED}Error: Virtual environment not found.${NC}"
        echo "Please run: python3 -m venv venv && source venv/bin/activate"
        exit 1
    fi
fi

# Install/upgrade PyInstaller
echo -e "${YELLOW}Installing PyInstaller...${NC}"
pip install --upgrade pyinstaller

# Clean previous builds
echo -e "${YELLOW}Cleaning previous builds...${NC}"
rm -rf "$BUILD_DIR" "$DIST_DIR"

# Create assets directory if not exists
mkdir -p "$SCRIPT_DIR/assets"

# Create a simple icon if not exists
if [[ ! -f "$SCRIPT_DIR/assets/icon.png" ]]; then
    echo -e "${YELLOW}Creating placeholder icon...${NC}"
    # Create a simple colored square as placeholder
    python3 -c "
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt
import sys

app = QApplication(sys.argv)
pixmap = QPixmap(256, 256)
pixmap.fill(QColor(76, 175, 80))  # Material Green

painter = QPainter(pixmap)
painter.setPen(Qt.GlobalColor.white)
font = QFont('Arial', 100, QFont.Weight.Bold)
painter.setFont(font)
painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, 'T')
painter.end()

pixmap.save('$SCRIPT_DIR/assets/icon.png')
print('Icon created!')
" 2>/dev/null || echo "Could not create icon, continuing..."
fi

# Build with PyInstaller
echo -e "${YELLOW}Building with PyInstaller...${NC}"
pyinstaller --clean "$SCRIPT_DIR/translate_immediately.spec"

# Check if build succeeded
if [[ ! -d "$DIST_DIR/$APP_NAME" ]]; then
    echo -e "${RED}Build failed!${NC}"
    exit 1
fi

echo
echo -e "${GREEN}Build successful!${NC}"
echo -e "Output: $DIST_DIR/$APP_NAME/"

# Calculate size
SIZE=$(du -sh "$DIST_DIR/$APP_NAME" | cut -f1)
echo -e "Size: $SIZE"

# Install option
if [[ "$1" == "--install" ]]; then
    echo
    echo -e "${YELLOW}Installing to /opt/$APP_ID...${NC}"
    
    sudo rm -rf "/opt/$APP_ID"
    sudo cp -r "$DIST_DIR/$APP_NAME" "/opt/$APP_ID"
    
    # Create symlink in /usr/local/bin
    sudo ln -sf "/opt/$APP_ID/$APP_NAME" "/usr/local/bin/$APP_ID"
    
    # Create .desktop file
    cat > "/tmp/$APP_ID.desktop" << EOF
[Desktop Entry]
Name=Translate Immediately
Comment=Instant translation with hotkeys (Ctrl+Alt)
Exec=/opt/$APP_ID/$APP_NAME
Icon=/opt/$APP_ID/assets/icon.png
Terminal=false
Type=Application
Categories=Utility;Education;
Keywords=translate;dictionary;language;
StartupNotify=true
EOF
    sudo mv "/tmp/$APP_ID.desktop" "/usr/share/applications/$APP_ID.desktop"
    
    echo -e "${GREEN}Installation complete!${NC}"
    echo "You can now run: $APP_ID"
    echo "Or find it in your application menu."
fi

# Create .deb package option
if [[ "$1" == "--deb" ]]; then
    echo
    echo -e "${YELLOW}Creating .deb package...${NC}"
    
    DEB_DIR="$BUILD_DIR/deb"
    DEB_NAME="${APP_ID}_${VERSION}_amd64"
    
    # Create directory structure
    mkdir -p "$DEB_DIR/$DEB_NAME/DEBIAN"
    mkdir -p "$DEB_DIR/$DEB_NAME/opt/$APP_ID"
    mkdir -p "$DEB_DIR/$DEB_NAME/usr/share/applications"
    mkdir -p "$DEB_DIR/$DEB_NAME/usr/local/bin"
    
    # Copy files
    cp -r "$DIST_DIR/$APP_NAME/"* "$DEB_DIR/$DEB_NAME/opt/$APP_ID/"
    
    # Create control file
    cat > "$DEB_DIR/$DEB_NAME/DEBIAN/control" << EOF
Package: $APP_ID
Version: $VERSION
Section: utils
Priority: optional
Architecture: amd64
Depends: libxcb-cursor0, xdotool, xclip
Maintainer: Your Name <your.email@example.com>
Description: Translate Immediately - Instant Translation Tool
 A desktop application that provides instant text translation
 using hotkeys (Ctrl+Alt + hover). Features include audio
 pronunciation, translation history, and a clean popup UI.
EOF

    # Create .desktop file
    cat > "$DEB_DIR/$DEB_NAME/usr/share/applications/$APP_ID.desktop" << EOF
[Desktop Entry]
Name=Translate Immediately
Comment=Instant translation with hotkeys (Ctrl+Alt)
Exec=/opt/$APP_ID/$APP_NAME
Icon=/opt/$APP_ID/assets/icon.png
Terminal=false
Type=Application
Categories=Utility;Education;
Keywords=translate;dictionary;language;
StartupNotify=true
EOF

    # Create symlink script
    cat > "$DEB_DIR/$DEB_NAME/DEBIAN/postinst" << EOF
#!/bin/bash
ln -sf /opt/$APP_ID/$APP_NAME /usr/local/bin/$APP_ID
EOF
    chmod 755 "$DEB_DIR/$DEB_NAME/DEBIAN/postinst"
    
    # Create removal script
    cat > "$DEB_DIR/$DEB_NAME/DEBIAN/postrm" << EOF
#!/bin/bash
rm -f /usr/local/bin/$APP_ID
EOF
    chmod 755 "$DEB_DIR/$DEB_NAME/DEBIAN/postrm"
    
    # Build .deb
    dpkg-deb --build "$DEB_DIR/$DEB_NAME"
    mv "$DEB_DIR/$DEB_NAME.deb" "$DIST_DIR/"
    
    echo -e "${GREEN}.deb package created!${NC}"
    echo "Output: $DIST_DIR/$DEB_NAME.deb"
    echo
    echo "Install with: sudo dpkg -i $DIST_DIR/$DEB_NAME.deb"
fi

echo
echo -e "${GREEN}Done!${NC}"
