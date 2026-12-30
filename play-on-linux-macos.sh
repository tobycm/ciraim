#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

UV="$PWD/.uv/uv"
if [ ! -x "$UV" ]; then
    curl -LsSf https://astral.sh/uv/install.sh | UV_INSTALL_DIR="$PWD/.uv" UV_NO_MODIFY_PATH=1 sh
fi

UV_CACHE_DIR="$PWD/.uv/cache" UV_PYTHON_INSTALL_DIR="$PWD/.uv/python" \
    "$UV" run ciraim
