#!/usr/bin/env bash
# Run the full quality gate against a local server that mimics GitHub Pages.
# Usage: bash tests/run_all.sh            (local)
#        bash tests/run_all.sh https://aicodedecode.github.io/powerbi-analyst-course/   (live)
set -euo pipefail
cd "$(dirname "$0")/.."
BASE="${1:-http://127.0.0.1:8765/powerbi-analyst-course/}"
if [[ "$BASE" == http://127.0.0.1* ]]; then
  python tests/serve.py 8765 >/dev/null 2>&1 &
  SERVER=$!
  trap 'kill $SERVER' EXIT
  sleep 1
fi
python tests/check_code.py
python tests/validate_html.py
python tests/check_external.py --skip-own-repo
python tests/crawl.py "$BASE"
python tests/a11y.py "$BASE"
python tests/interactions.py "$BASE"
python tests/learning.py "$BASE"
python tests/screenshots.py "$BASE"
echo "All checks passed."
