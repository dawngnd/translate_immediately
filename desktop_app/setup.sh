#!/bin/bash
# Script cài đặt dependencies cho Translate Immediately
# Chạy: chmod +x setup.sh && ./setup.sh

echo "================================================="
echo "  Translate Immediately - Setup Script"
echo "================================================="
echo ""

# Kiểm tra Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 chưa được cài đặt!"
    echo "   Vui lòng cài đặt Python 3.8+ trước."
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"

# Kiểm tra pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 chưa được cài đặt!"
    exit 1
fi

echo "✓ pip3 found"

# Linux: Cài đặt system dependencies
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo ""
    echo "Kiểm tra system dependencies cho Linux..."
    
    MISSING_DEPS=""
    
    # Kiểm tra xdotool
    if ! command -v xdotool &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS xdotool"
    else
        echo "✓ xdotool đã cài đặt"
    fi
    
    # Kiểm tra xclip
    if ! command -v xclip &> /dev/null; then
        MISSING_DEPS="$MISSING_DEPS xclip"
    else
        echo "✓ xclip đã cài đặt"
    fi
    
    # Kiểm tra Qt libraries
    if ! ldconfig -p | grep -q libxcb-cursor; then
        MISSING_DEPS="$MISSING_DEPS libxcb-cursor0"
    fi
    
    if ! ldconfig -p | grep -q libxcb-xinerama; then
        MISSING_DEPS="$MISSING_DEPS libxcb-xinerama0"
    fi
    
    # Cài đặt nếu thiếu
    if [ -n "$MISSING_DEPS" ]; then
        echo ""
        echo "Cần cài đặt:$MISSING_DEPS"
        echo "Yêu cầu quyền sudo để cài đặt..."
        echo ""
        
        # Kiểm tra sudo
        if ! command -v sudo &> /dev/null; then
            echo "❌ Không tìm thấy sudo. Vui lòng cài đặt thủ công:"
            echo "   apt-get install -y$MISSING_DEPS"
            exit 1
        fi
        
        sudo apt-get update
        sudo apt-get install -y $MISSING_DEPS
        
        if [ $? -eq 0 ]; then
            echo "✓ Đã cài đặt system dependencies"
        else
            echo "❌ Lỗi khi cài đặt. Vui lòng chạy thủ công:"
            echo "   sudo apt-get install -y$MISSING_DEPS"
            exit 1
        fi
    else
        echo "✓ Tất cả system dependencies đã được cài đặt"
    fi
fi

# Tạo virtual environment
echo ""
echo "Đang tạo virtual environment..."
python3 -m venv venv

# Activate venv
source venv/bin/activate

# Cài đặt Python dependencies
echo ""
echo "Đang cài đặt Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "================================================="
echo "  Cài đặt hoàn tất!"
echo "================================================="
echo ""
echo "Để chạy ứng dụng:"
echo "  1. Activate virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Chạy ứng dụng:"
echo "     python main.py"
echo ""
echo "Hướng dẫn sử dụng:"
echo "  • Nhấn Ctrl+Alt và bôi đen văn bản để dịch"
echo "  • Click phải vào icon tray để xem menu"
echo "  • Nhấn ESC để đóng popup"
echo ""
