#!/bin/bash
# Rebuilds the video workspace. Usage: bash setup.sh   (ROOT defaults to /home/claude)
set -e
S=$(cd "$(dirname "$0")" && pwd); ROOT=${ROOT:-/home/claude}; mkdir -p "$ROOT"; cp -r "$S"/kit/* "$ROOT"/
[ "$ROOT" = /home/claude ] || grep -rl /home/claude "$ROOT" --include=*.mjs --include=*.py --include=*.sh | xargs sed -i "s#/home/claude#$ROOT#g"
mkdir -p "$ROOT/film3/nm" "$ROOT/film5/out" "$ROOT/film5/fix"; ln -sfn ../film3/nm "$ROOT/film4/nm"; ln -sfn ../film3/nm "$ROOT/film5/nm"
(cd "$ROOT/film3/nm" && npm init -y >/dev/null && npm i --silent three@0.170.0 @napi-rs/canvas@1.2.1)
(cd "$ROOT/film4" && bash build.sh)
python3 -c "import numpy,scipy,soundfile,sherpa_onnx,kokoro_onnx,PIL,cv2" 2>/dev/null || pip install -q --break-system-packages numpy scipy soundfile sherpa-onnx kokoro-onnx pillow opencv-python-headless
# better pronunciation for the narrator (say.py needs it)
python3 -c "import misaki.en,en_core_web_sm" 2>/dev/null || { pip install -q --break-system-packages --only-binary :all: spacy; pip install -q --break-system-packages --no-deps misaki https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl; pip install -q --break-system-packages num2words addict regex; }
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s "$ROOT/voice/kokoro.onnx" ] || curl -sSfL -o "$ROOT/voice/kokoro.onnx" $K/kokoro-v1.0.onnx
[ -s "$ROOT/voice/voices.bin" ] || curl -sSfL -o "$ROOT/voice/voices.bin" $K/voices-v1.0.bin
M=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
if [ -z "$SKIP_ASR" ] && [ ! -d "$ROOT/asr/$M" ]; then cd "$ROOT/asr"; curl -sSfL -o m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$M.tar.bz2; tar xjf m.tar.bz2; rm m.tar.bz2; fi
echo setup ok
