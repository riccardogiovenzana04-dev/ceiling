#!/usr/bin/env bash
# Downloads the approved open-weight model from Ollama's official library,
# then checks its fingerprint against models/approved_models.json.
# Usage: ./scripts/setup_model.sh            (defaults to gemma3:4b)
set -euo pipefail
MODEL="${1:-gemma3:4b}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed. Install it from the official site first:"
  echo "  Mac:     brew install ollama   (or download from https://ollama.com/download)"
  echo "  Windows: https://ollama.com/download"
  echo "  Linux:   https://ollama.com/download/linux"
  exit 1
fi

if ! ollama list >/dev/null 2>&1; then
  echo "Ollama is installed but not running. Start it with: ollama serve   (or open the Ollama app)"
  exit 1
fi

EXPECTED=$(python3 -c "
import json,sys
m=[m for m in json.load(open('$ROOT/models/approved_models.json'))['models'] if m['name']=='$MODEL']
print(m[0]['weights_sha256'] if m else '')")
if [ -z "$EXPECTED" ]; then
  echo "✗ $MODEL is not in models/approved_models.json. Refusing to set it up."
  exit 1
fi

echo "Downloading $MODEL from Ollama's official library (about 3.4 GB the first time)..."
ollama pull "$MODEL"

BLOB_DIR="${OLLAMA_MODELS:-$HOME/.ollama/models}/blobs"
BLOB="$BLOB_DIR/sha256-$EXPECTED"
echo "Checking the fingerprint of the model weights..."
if [ ! -f "$BLOB" ]; then
  echo "✗ FINGERPRINT MISMATCH: the downloaded weights are not the approved ones (expected sha256:$EXPECTED)."
  echo "  Do not use this model. Tell the model owner listed in models/approved_models.json."
  exit 1
fi
ACTUAL=$(shasum -a 256 "$BLOB" 2>/dev/null | cut -c1-64 || sha256sum "$BLOB" | cut -c1-64)
if [ "$ACTUAL" != "$EXPECTED" ]; then
  echo "✗ FINGERPRINT MISMATCH: weights hash $ACTUAL, approved $EXPECTED. Do not use this model."
  exit 1
fi
echo "✓ $MODEL fingerprint matches the approved copy (sha256:${EXPECTED:0:12}…)."
echo "Quick test:"
ollama run "$MODEL" "Reply with exactly: Gemma is ready." 2>/dev/null | head -1
