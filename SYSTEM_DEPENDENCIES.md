# System Dependencies

Required binaries that must be installed on the host system. This project has zero pip/npm dependencies (Python stdlib only, Bash scripts).

## Required

| Binary | Min Version | Purpose | Install (Ubuntu/Debian) |
|--------|-------------|---------|------------------------|
| `bash` | 4.0+ | All CLI scripts and library modules | Pre-installed |
| `python3` | 3.8+ | File analysis, date scheduling, commit planning | `sudo apt install python3` |
| `git` | 2.0+ | Repository init, commit, push | `sudo apt install git` |
| `kitty` | any | Parallel terminal tab orchestration via IPC | `sudo apt install kitty` |
| `gh` | 2.0+ | GitHub repo creation and push | [cli.github.com](https://cli.github.com) |

## Optional

| Binary | Purpose | Install |
|--------|---------|---------|
| `notify-send` | Desktop notifications on review-ready | `sudo apt install libnotify-bin` |
| `code-buddy` | Post-ship folder move automation | Custom tool |
| `claude` | Headless `/repopipeline` execution in workers | [claude.ai/claude-code](https://claude.ai/claude-code) |
| `pytest` | Run Python test suite | `pip install pytest` |
| `shellcheck` | Lint bash scripts | `sudo apt install shellcheck` |

## Verification

```bash
# Check all required tools
for cmd in bash python3 git kitty gh; do
  command -v "$cmd" > /dev/null && echo "OK: $cmd" || echo "MISSING: $cmd"
done
```

## Notes

- macOS requires GNU coreutils for `readlink -f` (install via `brew install coreutils`)
- Kitty must support `--instance-group` and `kitty @` remote control (any recent version)
- `gh auth login` must be completed before first use of `blitz ship`
