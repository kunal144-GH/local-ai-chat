#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"

mkdir -p "$PROJECT_DIR/build"
sips -s format icns "$PROJECT_DIR/app_logo.png" \
    --out "$PROJECT_DIR/build/app_logo.icns" >/dev/null

"$PYTHON" -m PyInstaller --noconfirm --clean --windowed \
    --name "Local AI Chat" \
    --icon "$PROJECT_DIR/build/app_logo.icns" \
    --add-data "$PROJECT_DIR/app_logo_desktop.ico:." \
    --add-data "$PROJECT_DIR/app_logo.ico:." \
    --add-data "$PROJECT_DIR/app_logo.png:." \
    --add-data "$PROJECT_DIR/app_logo2.png:." \
    --add-data "$PROJECT_DIR/app_logo.ico.png:." \
    --add-data "$PROJECT_DIR/app_logo_small.png:." \
    --add-data "$PROJECT_DIR/assets:assets" \
    --collect-all google.antigravity \
    --collect-all edge_tts \
    --collect-all spellchecker \
    --distpath "$PROJECT_DIR/dist" \
    --workpath "$PROJECT_DIR/build/pyinstaller" \
    --specpath "$PROJECT_DIR/build" \
    "$PROJECT_DIR/local_chat_app.py"

ARCH="$(uname -m)"
case "$ARCH" in
    arm64|x86_64) ;;
    *)
        echo "Unsupported macOS architecture: $ARCH" >&2
        exit 1
        ;;
esac

ditto -c -k --sequesterRsrc --keepParent \
    "$PROJECT_DIR/dist/Local AI Chat.app" \
    "$PROJECT_DIR/dist/Local AI Chat-macOS-$ARCH.zip"

echo "Build complete: $PROJECT_DIR/dist/Local AI Chat-macOS-$ARCH.zip"
