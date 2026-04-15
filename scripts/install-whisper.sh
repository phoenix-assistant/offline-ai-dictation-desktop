#!/usr/bin/env bash
set -euo pipefail

# Helper script to install whisper.cpp and download a model

WHISPER_DIR="${HOME}/whisper.cpp"
MODEL="${1:-base.en}"

echo "📦 Installing whisper.cpp..."

if [ -d "$WHISPER_DIR" ]; then
  echo "   Already cloned at $WHISPER_DIR"
  cd "$WHISPER_DIR" && git pull
else
  git clone https://github.com/ggerganov/whisper.cpp.git "$WHISPER_DIR"
  cd "$WHISPER_DIR"
fi

echo "🔨 Building..."
if command -v cmake &>/dev/null; then
  cmake -B build && cmake --build build --config Release
  echo "   Binary: $WHISPER_DIR/build/bin/main"
else
  make -j"$(nproc 2>/dev/null || sysctl -n hw.ncpu)"
  echo "   Binary: $WHISPER_DIR/main"
fi

echo "📥 Downloading model: $MODEL..."
bash ./models/download-ggml-model.sh "$MODEL"

echo ""
echo "✅ Done! Set these environment variables:"
echo "   export WHISPER_PATH=$WHISPER_DIR/build/bin/main"
echo "   export WHISPER_MODEL=$WHISPER_DIR/models/ggml-${MODEL}.bin"
