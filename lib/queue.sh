#!/bin/bash
# queue.sh — Atomic queue operations with lock files
# Used by blitz-dispatch to manage the repo queue

QUEUE_FILE="${BLITZ_QUEUE:-/tmp/blitz-queue.list}"
QUEUE_LOCK="${QUEUE_FILE}.lock"

queue_init() {
  local portfolio_dir="$1"
  local queue_dir="${2:-00-QUEUE}"
  : > "$QUEUE_FILE"
  for repo in "$portfolio_dir/$queue_dir"/*/; do
    [ -d "$repo" ] || continue
    echo "$repo" >> "$QUEUE_FILE"
  done
  local count
  count=$(wc -l < "$QUEUE_FILE")
  echo "$count"
}

queue_lock() {
  local timeout=10
  local elapsed=0
  while ! mkdir "$QUEUE_LOCK" 2>/dev/null; do
    sleep 0.5
    elapsed=$((elapsed + 1))
    if [ "$elapsed" -ge "$timeout" ]; then
      echo "ERROR: Queue lock timeout" >&2
      return 1
    fi
  done
  echo $$ > "$QUEUE_LOCK/pid"
}

queue_unlock() {
  rm -rf "$QUEUE_LOCK"
}

queue_pop() {
  queue_lock || return 1
  local first
  first=$(head -1 "$QUEUE_FILE" 2>/dev/null)
  if [ -z "$first" ]; then
    queue_unlock
    return 1
  fi
  sed -i '1d' "$QUEUE_FILE"
  queue_unlock
  echo "$first"
}

queue_peek() {
  head -1 "$QUEUE_FILE" 2>/dev/null
}

queue_len() {
  wc -l < "$QUEUE_FILE" 2>/dev/null || echo 0
}

queue_list() {
  cat "$QUEUE_FILE" 2>/dev/null
}
