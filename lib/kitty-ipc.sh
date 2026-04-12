#!/bin/bash
# kitty-ipc.sh — Kitty remote control abstraction
# Wraps kitty @ commands for tab management and IPC

BLITZ_SOCK="${BLITZ_SOCK:-/tmp/blitz-sock}"

kitty_cmd() {
  kitty @ --to "unix:${BLITZ_SOCK}" "$@" 2>/dev/null
}

kitty_find_sock() {
  local sock
  sock=$(find /tmp -name "blitz-sock*" 2>/dev/null | sort | tail -1)
  if [ -n "$sock" ]; then
    BLITZ_SOCK="$sock"
    echo "$sock"
  fi
}

kitty_launch_window() {
  kitty --detach --instance-group blitz-session \
    --title "Pipeline Blitz" \
    -o allow_remote_control=yes \
    -o "listen_on=unix:${BLITZ_SOCK}" \
    -o background=#000000 \
    -o background_opacity=0.9 \
    -o tab_bar_style=powerline \
    -o tab_bar_edge=top \
    -o "active_tab_foreground=#000000" \
    -o "active_tab_background=#ff6600" \
    -o "inactive_tab_foreground=#888888" \
    -o "inactive_tab_background=#1a1a2e"

  # Wait for socket
  local tries=0
  while [ ! -S "${BLITZ_SOCK}" ] && [ "$tries" -lt 20 ]; do
    sleep 0.5
    tries=$((tries + 1))
    kitty_find_sock > /dev/null
  done

  [ -S "${BLITZ_SOCK}" ] && return 0 || return 1
}

kitty_launch_tab() {
  local title="$1"
  local cwd="$2"
  local cmd="$3"

  kitty_cmd new-tab --title "$title" --cwd "$cwd" bash -c "$cmd; exec bash"
  sleep 0.5

  # Return the window ID of the new tab
  kitty_cmd ls | python3 -c "
import json, sys
data = json.load(sys.stdin)
for win in data:
  for tab in win.get('tabs', []):
    if tab.get('title','') == '$title':
      for w in tab.get('windows', []):
        print(w.get('id', ''))
        sys.exit(0)
" 2>/dev/null
}

kitty_set_title() {
  local wid="$1"
  local title="$2"
  kitty_cmd set-tab-title --match "id:$wid" "$title"
}

kitty_send_text() {
  local wid="$1"
  local text="$2"
  kitty_cmd send-text --match "id:$wid" "$text"
}

kitty_get_text() {
  local wid="$1"
  kitty_cmd get-text --match "id:$wid"
}

kitty_screenshot() {
  local wid="$1"
  local output="${2:-/tmp/blitz-screenshot.png}"
  DISPLAY=:1 XAUTHORITY=/run/user/1000/gdm/Xauthority import -window "$wid" "$output" 2>/dev/null
}

kitty_close_tab() {
  local wid="$1"
  kitty_cmd close-tab --match "id:$wid"
}

kitty_list_tabs() {
  kitty_cmd ls | python3 -c "
import json, sys
data = json.load(sys.stdin)
for win in data:
  for tab in win.get('tabs', []):
    title = tab.get('title', '?')
    for w in tab.get('windows', []):
      wid = w.get('id', 0)
      print(f'{wid}|{title}')
" 2>/dev/null
}

kitty_kill_blitz() {
  # Kill only kitty processes in the blitz-session instance group
  local pids
  pids=$(pgrep -f "kitty.*instance-group blitz-session" 2>/dev/null || true)
  if [ -n "$pids" ]; then
    echo "$pids" | while read -r pid; do
      kill "$pid" 2>/dev/null || true
    done
  fi
  rm -f /tmp/blitz-sock* /tmp/blitz-queue* /tmp/blitz-state.json
}
