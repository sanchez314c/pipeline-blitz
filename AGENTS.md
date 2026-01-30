# AGENTS.md

## AI Agent Instructions for Pipeline Blitz

### Project Type
Bash + Python CLI tool. No build step. No UI. No server.

### File Map
- `bin/blitz` -- CLI entry point, routes subcommands
- `bin/blitz-dispatch` -- Queue manager, spawns Kitty tabs, monitors workers
- `bin/blitz-worker` -- Runs inside each Kitty tab, executes pipeline
- `bin/blitz-rewind` -- Git history reconstruction for a single repo
- `bin/blitz-post-approve` -- GitHub push and folder management
- `lib/queue.sh` -- Atomic queue operations (lock file based)
- `lib/kitty-ipc.sh` -- Kitty terminal remote control wrapper
- `lib/decompose.py` -- File mtime analysis, commit clustering, JSON plan output
- `lib/schedule.py` -- Work-schedule date snapping and date generation
- `config/blitz.conf` -- Runtime configuration

### Code Rules
- Bash: 2-space indent, shellcheck clean, all variables quoted
- Python: standard library only, no pip dependencies
- Paths work on Linux and macOS
- bin/ scripts are thin wrappers; logic goes in lib/
- No hardcoded absolute paths (use relative from SCRIPT_DIR)

### Testing
- `shellcheck bin/* lib/*.sh` must pass with zero warnings
- `python3 -m pytest tests/ -v` must pass
- `python3 -m py_compile lib/*.py` must succeed

### What NOT to Change
- Git author identity in blitz-rewind (hardcoded intentionally)
- Work schedule defaults in schedule.py and blitz.conf
- GitHub username default (user configures via env var)
- Kitty-specific IPC (core requirement, not abstractable)
