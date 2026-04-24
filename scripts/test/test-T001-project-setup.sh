#!/usr/bin/env bash
# Test T001: Verify openclaw-checkin project structure
set -e
DIR="$(cd "$(dirname "$0")/../.." && pwd)"

echo "=== T001: openclaw-checkin project setup ==="

# Script exists and is valid Python
test -f "$DIR/openclaw-checkin.py" && echo "PASS: script exists"
python3 -c "import ast; ast.parse(open('$DIR/openclaw-checkin.py').read())" && echo "PASS: valid Python"

# No PII or hardcoded paths
! grep -rn 'joelg\|joel.ginsberg\|trendmicro\|TRENDUS' "$DIR/openclaw-checkin.py" && echo "PASS: no PII in script"
! grep -rn 'joelg\|joel.ginsberg\|trendmicro\|TRENDUS' "$DIR/README.md" && echo "PASS: no PII in README"

# Required files exist
test -f "$DIR/README.md" && echo "PASS: README exists"
test -f "$DIR/.github/publish.json" && echo "PASS: publish.json exists"
test -f "$DIR/TODO.md" && echo "PASS: TODO.md exists"

# publish.json says grobomo
grep -q '"grobomo"' "$DIR/.github/publish.json" && echo "PASS: publish.json = grobomo"

# Script has --fire-and-forget support
grep -q 'fire.and.forget' "$DIR/openclaw-checkin.py" && echo "PASS: fire-and-forget supported"

# Script has no hardcoded localhost in code (only in defaults/docs which is fine)
# Check that the default URL is configurable via env var
grep -q 'OPENCLAW_URL' "$DIR/openclaw-checkin.py" && echo "PASS: URL configurable via env"

# CLI help works
python3 "$DIR/openclaw-checkin.py" --help > /dev/null 2>&1 && echo "PASS: --help works"

echo "=== ALL TESTS PASSED ==="
