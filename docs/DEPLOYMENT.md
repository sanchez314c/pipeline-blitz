# Deployment

Pipeline Blitz runs locally. There is no server deployment. It operates directly on your filesystem and interacts with GitHub via the `gh` CLI.

## Installation as System Tool

Option 1: Symlink to PATH
```bash
ln -s /path/to/pipeline-blitz/bin/blitz ~/bin/blitz
```

Option 2: Add to PATH
```bash
echo 'export PATH="/path/to/pipeline-blitz/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BLITZ_MAX_PARALLEL` | 6 | Concurrent Kitty tabs |
| `BLITZ_POLL_INTERVAL` | 30 | Status check interval (seconds) |
| `BLITZ_GITHUB_USER` | sanchez314c | GitHub username for repo creation |
| `BLITZ_QUEUE` | /tmp/blitz-queue.list | Queue file location |
| `BLITZ_SOCK` | /tmp/blitz-sock | Kitty IPC socket path |

## Temp Files

Pipeline Blitz creates temporary files during operation:
- `/tmp/blitz-queue.list` -- repo queue
- `/tmp/blitz-queue.list.lock` -- queue lock file
- `/tmp/blitz-state.json` -- session state
- `/tmp/blitz-sock*` -- Kitty IPC sockets
- `$REPO/.blitz-status` -- per-repo status flags (cleaned up after shipping)

All temp files are cleaned up by `blitz kill`.

## GitHub Authentication

Ensure `gh` is authenticated before running:
```bash
gh auth status
```
