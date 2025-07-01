# Tech Stack

## Languages

| Language | Version | Usage |
|----------|---------|-------|
| Bash | 4+ | All CLI scripts (bin/), queue and IPC libraries (lib/*.sh) |
| Python | 3.8+ | File analysis (decompose.py), date scheduling (schedule.py) |

## Dependencies

### System Tools
| Tool | Purpose |
|------|---------|
| git | Repository initialization, commit creation, push |
| Kitty | Terminal multiplexer for parallel tab management |
| gh (GitHub CLI) | Repository creation and push to GitHub |
| notify-send | Desktop notifications (optional, Linux only) |

### Python Packages
None. Standard library only: `os`, `sys`, `json`, `re`, `datetime`, `pathlib`, `collections`, `random`, `argparse`, `subprocess`.

## Runtime

- No build step. All code is interpreted.
- No package manager. No `pip install`, no `npm install`.
- Kitty IPC uses Unix domain sockets at `/tmp/blitz-sock`.
- Queue persistence uses flat files at `/tmp/blitz-queue.list`.

## Platform Support

| Platform | Status |
|----------|--------|
| Linux | Full support |
| macOS | Requires GNU coreutils for `readlink -f` |
| Windows | Not supported |
