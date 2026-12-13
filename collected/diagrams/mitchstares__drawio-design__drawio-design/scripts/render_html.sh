#!/usr/bin/env bash
# Render an original diagram-design HTML example to PNG for side-by-side review.
# Usage: render_html.sh <file.html> <out.png> [width] [height]
set -euo pipefail
w=${3:-1100}; h=${4:-900}
chromium --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size="$w,$h" --screenshot="$2" "file://$(realpath "$1")" >/dev/null 2>&1
echo "$2"
