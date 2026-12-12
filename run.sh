#!/usr/bin/env bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "========================================================="
echo "      SHREE VISHWAKARMA INDUSTRY - BILLING SOFTWARE"
echo "========================================================="
echo ""

# Ensure homebrew binaries/libraries are discoverable on macOS
if [ "$(uname)" = "Darwin" ]; then
    export PATH="/opt/homebrew/bin:$PATH"
    export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_FALLBACK_LIBRARY_PATH"
fi

echo "[INFO] Starting local billing server on http://127.0.0.1:8000"
(sleep 1 && open http://127.0.0.1:8000 2>/dev/null || xdg-open http://127.0.0.1:8000 2>/dev/null || true) &

python -m uvicorn main:app --host 127.0.0.1 --port 8000
