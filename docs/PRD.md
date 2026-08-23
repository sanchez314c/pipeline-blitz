# Product Requirements Document: Pipeline Blitz

## Problem Statement

Shipping a portfolio of 20-40 repos through a quality pipeline (lint, audit, docs, restyle, code review) is serial and slow when done one at a time. Each repo takes 15-45 minutes through `/repopipeline`. Multiply by 30 repos and you're looking at days of babysitting.

Additionally, repos need realistic git history (backdated commits that follow actual work patterns) before pushing to GitHub, so the commit timeline reflects when the code was actually written rather than "one giant commit today."

## Solution

Pipeline Blitz is a parallel repo pipeline dispatcher that:

1. Queues all repos from a portfolio directory
2. Launches N parallel Kitty terminal tabs, each running `/repopipeline` autonomously
3. Monitors all workers for completion/failure via status flags
4. Pauses at the review gate for human visual inspection
5. After approval, reconstructs git history with backdated commits snapped to realistic work-schedule hours
6. Pushes to GitHub and moves the repo to the SHIPPED folder

## Core Features

### 1. Parallel Dispatch (`blitz start`)
- Scans `00-QUEUE/` for repos pending pipeline
- Spawns up to `BLITZ_MAX_PARALLEL` (default 6) Kitty tabs simultaneously
- Each tab runs `claude --dangerously-skip-permissions -p "/repopipeline"` autonomously
- As workers finish, new repos are dequeued and spawned

### 2. Queue Management (`lib/queue.sh`)
- File-based queue with atomic lock-file operations
- Pop/peek/len operations with timeout-based locking
- Thread-safe for concurrent worker access

### 3. Kitty IPC Orchestration (`lib/kitty-ipc.sh`)
- Launches a dedicated Kitty instance group (`blitz-session`)
- Socket-based remote control for tab creation, title updates, text injection
- Visual status in tab titles: `[REVIEW]`, `[REWIND]`, `[SHIPPING]`, `[FAILED]`

### 4. Worker Lifecycle (`blitz-worker`)
- Runs inside each Kitty tab
- Executes the full `/repopipeline` skill via Claude Code headless
- Writes `.blitz-status` flag file on completion (REVIEW_READY or FAILED)
- Stays alive waiting for dispatcher to take over post-approval

### 5. Git History Reconstruction (`blitz rewind`)
- Analyzes file modification times via `decompose.py`
- Clusters files into logical commit groups by role: scaffold, core, api, features, ui, tests, docs, polish
- Assigns dates within realistic work windows via `schedule.py`
- Supports learning-arc ordering (project N of M gets proportionally earlier dates)
- Wipes existing git, inits fresh, replays commits with backdated `GIT_AUTHOR_DATE`/`GIT_COMMITTER_DATE`

### 6. Work Schedule Snapping (`lib/schedule.py`)
- Mon-Thu: 5:00 PM to 2:30 AM (evening/night coding sessions)
- Fri-Sun: 8:00 AM to midnight (full-day weekend sessions)
- Random minute/second jitter for natural-looking timestamps
- Range generation for spreading N commits across a date span

### 7. File Decomposition (`lib/decompose.py`)
- Walks repo, collects file mtimes and classifies by role using regex patterns
- Clusters into logical commits (splits large groups by subdirectory)
- Caps commit count at min(25, max(5, file_count/15))
- Outputs JSON commit plan consumed by `blitz-rewind`

### 8. GitHub Ship (`blitz ship`)
- Creates GitHub repo via `gh repo create` (or force-pushes to existing)
- Extracts description from README first line
- Moves repo to SHIPPED folder via `code-buddy move`
- Cleans up blitz status flags

## Architecture

```
bin/blitz (CLI router)
  |
  +-- blitz-dispatch (orchestrator)
  |     |-- lib/queue.sh (atomic queue)
  |     |-- lib/kitty-ipc.sh (terminal IPC)
  |     +-- spawns N x blitz-worker
  |
  +-- blitz-worker (per-repo pipeline runner)
  |     +-- claude --dangerously-skip-permissions -p "/repopipeline"
  |
  +-- blitz-rewind (git history builder)
  |     |-- lib/decompose.py (file analysis + commit planning)
  |     +-- lib/schedule.py (work-hour date snapping)
  |
  +-- blitz-post-approve (GitHub push + folder move)
        +-- gh CLI
```

## Data Flow

1. User runs `blitz start [portfolio-dir]`
2. `blitz-dispatch` scans `00-QUEUE/*/` into `/tmp/blitz-queue.list`
3. Kitty window launches with socket IPC
4. Up to 6 tabs spawn, each running `blitz-worker <repo-path>`
5. Workers write `.blitz-status = REVIEW_READY` on pipeline completion
6. Dispatcher detects flag, updates tab title, sends desktop notification
7. User reviews in the tab, then dispatcher calls `approve_worker`
8. Approval triggers: `blitz-rewind` (history) then `blitz-post-approve` (push)
9. Worker tab closes, next repo dequeues

## Dependencies

| Dependency | Purpose | Required |
|-----------|---------|----------|
| Bash 4+ | Shell scripts | Yes |
| Python 3.8+ | decompose.py, schedule.py | Yes |
| Kitty terminal | Parallel tab orchestration via IPC | Yes |
| Claude Code CLI | Headless `/repopipeline` execution | Yes |
| GitHub CLI (`gh`) | Repo creation and push | Yes |
| `notify-send` | Desktop notifications | Optional |
| `code-buddy` | Post-ship folder move | Optional |

## Configuration

File: `config/blitz.conf`

| Variable | Default | Description |
|----------|---------|-------------|
| `BLITZ_MAX_PARALLEL` | 6 | Max concurrent pipeline tabs |
| `BLITZ_POLL_INTERVAL` | 30 | Seconds between status checks |
| `BLITZ_GITHUB_USER` | sanchez314c | GitHub username for repo creation |
| `BLITZ_ARC_START` | 2025-07-01 | Learning arc start date |
| `BLITZ_ARC_END` | 2026-04-07 | Learning arc end date |

## Success Metrics

- Process 30 repos in under 4 hours (vs 15+ hours serial)
- All repos ship with 5-25 realistic backdated commits
- Zero manual intervention between start and visual review gate
- All commit timestamps fall within defined work schedule windows
- GitHub repos created with proper descriptions and clean history
