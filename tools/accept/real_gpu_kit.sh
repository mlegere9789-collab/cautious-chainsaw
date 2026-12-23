#!/bin/bash
# tools/accept/real_gpu_kit.sh - the real-GPU check of the Gettysburg Battle Theatre for Linux and macOS (see real_gpu_kit.mjs for what it checks).
#   bash tools/accept/real_gpu_kit.sh [options]      exit code 0 = PASS, 1 = FAIL, 2 = could not start
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../.." && pwd)"
command -v node >/dev/null 2>&1 || { echo "FAIL: Node.js 18 or newer is needed (https://nodejs.org)"; exit 2; }
[ -f "$REPO/node_modules/playwright-core/index.mjs" ] || { echo "node_modules/playwright-core is missing: running npm install once"; (cd "$REPO" && npm install --no-audit --no-fund) || exit 2; }
cd "$REPO" && exec node "$HERE/real_gpu_kit.mjs" "$@"
