# Architecture

## System Design

Pipeline Blitz uses a dispatcher-worker pattern with IPC via the filesystem. The dispatcher manages a queue of repositories and spawns workers in parallel Kitty terminal tabs. Workers signal their status through flag files, and the dispatcher polls for state changes.

## Component Map

```
bin/
  blitz              CLI entry point. Routes commands to subcommands.
  blitz-dispatch     Queue manager. Spawns workers, polls status, handles approvals.
  blitz-worker       Runs inside each Kitty tab. Executes pipeline, writes status flags.
  blitz-rewind       Orchestrates git history reconstruction for a single repo.
  blitz-post-approve Creates GitHub repo, pushes, moves folder.

lib/
  queue.sh           Atomic queue with lock files. Init, pop, peek, len operations.
  kitty-ipc.sh       Kitty remote control wrapper. Tab spawn, title, close, kill.
  decompose.py       File mtime analysis. Classifies files, clusters into commits.
  schedule.py        Work-schedule date snapping. Generates dates within work windows.

config/
  blitz.conf         Runtime configuration. Parallelism, schedule, GitHub user.
```

## Communication

- **Dispatch -> Worker**: Kitty IPC (socket-based tab spawn with command)
- **Worker -> Dispatch**: Filesystem flag (`$REPO/.blitz-status` with values `REVIEW_READY` or `FAILED`)
- **Dispatch -> User**: Desktop notification via `notify-send`, terminal output
- **Queue state**: Flat file at `/tmp/blitz-queue.list` with lock file for atomic access
- **Session state**: JSON at `/tmp/blitz-state.json`

## Concurrency Model

The dispatcher runs a single-threaded polling loop. Workers are fully independent processes in separate Kitty tabs. Queue access is serialized via lock files. No shared memory, no threads, no sockets between components.

## Git Rewind Pipeline

```
repo path -> decompose.py (scan files, classify roles, cluster commits)
  -> schedule.py (snap dates to work windows)
  -> JSON commit plan (message, files, date per commit)
  -> blitz-rewind (init git, execute commits with backdated env vars)
  -> final git repo with realistic history
```
