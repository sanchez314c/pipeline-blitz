# CLAUDE.md — Pipeline Blitz

## Project Overview
Parallel repo pipeline dispatcher with git history reconstruction. Bash + Python, ~980 LOC.

## File Map
- `bin/blitz` — Main CLI entry point
- `bin/blitz-dispatch` — Queue manager, kitty tab orchestrator, monitoring loop
- `bin/blitz-worker` — Per-tab lifecycle (runs repopipeline, signals review-ready)
- `bin/blitz-rewind` — Git history reconstruction wrapper
- `bin/blitz-post-approve` — GitHub push + code-buddy move
- `lib/queue.sh` — Atomic queue operations with lock files
- `lib/kitty-ipc.sh` — Kitty remote control abstraction
- `lib/schedule.py` — Work-schedule date snapping
- `lib/decompose.py` — File mtime analysis, commit clustering, date assignment

## Tech Stack
- Bash 4+ (all bin/ and lib/*.sh)
- Python 3.8+ (lib/schedule.py, lib/decompose.py)
- Kitty terminal IPC (socket-based remote control)
- GitHub CLI (gh) for repo creation

## Development Rules
- Bash scripts: shellcheck clean, 2-space indent
- Python: standard library only, no pip dependencies
- All paths must work on both Linux and macOS
- Test with: `shellcheck bin/* lib/*.sh`
