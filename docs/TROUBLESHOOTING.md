# Troubleshooting

## Kitty socket not found

**Symptom**: `blitz start` fails with "Failed to launch Kitty window"

**Fix**: Check that Kitty is installed and accessible. The socket is created at `/tmp/blitz-sock`. If a previous session crashed, clean up stale sockets:
```bash
rm -f /tmp/blitz-sock*
```

## Queue lock timeout

**Symptom**: Worker hangs or prints "ERROR: Queue lock timeout"

**Fix**: A previous process left a stale lock file. Remove it:
```bash
rm -f /tmp/blitz-queue.list.lock
```

## No source files found

**Symptom**: `blitz analyze` returns `{"error": "No source files found"}`

**Fix**: The repo contains no files with recognized source extensions (.ts, .js, .py, .go, etc.). Check that the repo path is correct and contains actual source code.

## gh authentication failed

**Symptom**: `blitz ship` fails with permission errors

**Fix**: Authenticate with GitHub CLI:
```bash
gh auth login
gh auth status
```

## Commits have wrong dates

**Symptom**: Git log shows dates that don't match when you wrote the code

**Cause**: File modification timestamps were changed (by copying, extracting, or syncing). Use `--index` and `--total` flags to use learning-arc dates instead:
```bash
./bin/blitz rewind /path/to/repo 5 28
```

## readlink: illegal option -- f (macOS)

**Fix**: Install GNU coreutils:
```bash
brew install coreutils
```
Then either alias `readlink` to `greadlink` or use the full path.

## Worker stuck in REVIEW_READY

**Symptom**: Tab shows `[REVIEW]` but nothing happens

**Cause**: The dispatcher is waiting for you to approve. Use the dispatch approve command or check the blitz state:
```bash
blitz status
```
