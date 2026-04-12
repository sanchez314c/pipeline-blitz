#!/bin/bash
# run-tests.sh -- Run all tests for Pipeline Blitz
set +e  # Tests check exit codes manually; do not abort on failure

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PASS=0
FAIL=0
TOTAL=0

green='\033[0;32m'
red='\033[0;31m'
bold='\033[1m'
reset='\033[0m'

report() {
  local status="$1"
  local name="$2"
  TOTAL=$((TOTAL + 1))
  if [ "$status" -eq 0 ]; then
    PASS=$((PASS + 1))
    echo -e "  ${green}PASS${reset}  $name"
  else
    FAIL=$((FAIL + 1))
    echo -e "  ${red}FAIL${reset}  $name"
  fi
}

echo -e "${bold}Pipeline Blitz Test Suite${reset}"
echo "================================"
echo ""

# -- Bash tests --
echo -e "${bold}Bash Tests${reset}"

# Test 1: blitz help
"$SCRIPT_DIR/bin/blitz" help > /dev/null 2>&1
report $? "blitz help exits cleanly"

# Test 2: blitz version
OUTPUT=$("$SCRIPT_DIR/bin/blitz" version 2>&1)
echo "$OUTPUT" | grep -q "pipeline-blitz"
report $? "blitz version outputs version string"

# Test 3: blitz analyze with missing path
"$SCRIPT_DIR/bin/blitz" analyze 2>&1 | grep -q "Usage"
report $? "blitz analyze shows usage when no path given"

# Test 4: blitz rewind with missing path
"$SCRIPT_DIR/bin/blitz" rewind 2>&1 | grep -q "Usage"
report $? "blitz rewind shows usage when no path given"

# Test 5: blitz ship with missing path
"$SCRIPT_DIR/bin/blitz" ship 2>&1 | grep -q "Usage"
report $? "blitz ship shows usage when no path given"

# Test 6: queue operations
source "$SCRIPT_DIR/lib/queue.sh"
TEST_QUEUE_DIR=$(mktemp -d)
mkdir -p "$TEST_QUEUE_DIR/00-QUEUE/repo-a" "$TEST_QUEUE_DIR/00-QUEUE/repo-b" "$TEST_QUEUE_DIR/00-QUEUE/repo-c"
export BLITZ_QUEUE="/tmp/blitz-test-queue-$$.list"

QCOUNT=$(queue_init "$TEST_QUEUE_DIR")
[ "$QCOUNT" -eq 3 ]
report $? "queue_init finds 3 repos"

QLEN=$(queue_len)
[ "$QLEN" -eq 3 ]
report $? "queue_len returns 3"

FIRST=$(queue_pop)
[ -n "$FIRST" ]
report $? "queue_pop returns a value"

QLEN2=$(queue_len)
[ "$QLEN2" -eq 2 ]
report $? "queue_len is 2 after pop"

rm -rf "$TEST_QUEUE_DIR" "$BLITZ_QUEUE" "${BLITZ_QUEUE}.lock"

echo ""

# -- Python tests --
echo -e "${bold}Python Tests${reset}"

# Test 7: decompose.py on self
PLAN=$("$SCRIPT_DIR/bin/blitz" analyze "$SCRIPT_DIR" 2>&1)
echo "$PLAN" | python3 -c "import json,sys; d=json.load(sys.stdin); assert 'total_commits' in d" 2>/dev/null
report $? "decompose.py generates valid JSON plan for self"

# Test 8: schedule.py snap
SNAPPED=$(python3 "$SCRIPT_DIR/lib/schedule.py" "2025-11-12T10:00:00" 2>&1)
echo "$SNAPPED" | grep -qE "^[0-9]{4}-"
report $? "schedule.py snaps a date"

# Test 9: schedule.py range
DATES=$(python3 "$SCRIPT_DIR/lib/schedule.py" --range "2025-07-01" "2026-01-01" 5 2>&1)
COUNT=$(echo "$DATES" | wc -l)
[ "$COUNT" -eq 5 ]
report $? "schedule.py generates 5 dates in range"

# Test 10: pytest if available
if command -v pytest > /dev/null 2>&1 || python3 -m pytest --version > /dev/null 2>&1; then
  python3 -m pytest "$SCRIPT_DIR/tests/" -v --tb=short 2>&1
  report $? "pytest suite passes"
else
  echo "  SKIP  pytest not installed"
fi

echo ""
echo "================================"
echo -e "${bold}Results: $PASS passed, $FAIL failed, $TOTAL total${reset}"

if [ "$FAIL" -gt 0 ]; then
  exit 1
fi
