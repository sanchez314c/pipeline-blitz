# Product Requirements Document: Pipeline Blitz

## Overview
Pipeline Blitz is a CLI tool that parallelizes repository processing pipelines across multiple Kitty terminal tabs, reconstructs realistic git commit histories from file modification timestamps, and automates GitHub publishing. It targets developers who have built many projects locally and need to get them all published with natural-looking commit histories.

## Problem Statement
Publishing many local projects to GitHub is tedious when done one at a time. Each repo needs a realistic commit history (not a single "initial commit"), GitHub repo creation, and file management. Doing this manually for 20+ repos takes days.

## Solution
A dispatcher that manages a queue of repositories, spawns parallel processing sessions in Kitty terminal tabs, monitors their status, and automates the entire publish workflow: pipeline execution, git history reconstruction, GitHub push, and folder management.

## Core Features

### 1. Parallel Pipeline Dispatch
- Queue-based repo management with atomic lock file operations
- Configurable parallelism (default: 6 concurrent sessions)
- Kitty terminal IPC for tab spawning, title updates, and lifecycle management
- Status monitoring loop with desktop notifications when repos are ready for review

### 2. Git Rewind (History Reconstruction)
- File modification timestamp analysis to determine when code was actually written
- Automatic classification of files into roles: scaffold, core, api, features, ui, tests, docs, polish
- Clustering files into logical commit groups (5-25 commits per repo)
- Work-schedule-aware date snapping: Mon-Thu 5PM-2:30AM, Fri-Sun 8AM-midnight
- Learning-arc date ordering for projects that are part of a progression
- Backdated commit execution with author/committer date overrides

### 3. Auto Ship
- GitHub repo creation via `gh` CLI
- Force-push support for existing repos
- Integration with `code-buddy` for folder transitions (QUEUE -> SHIPPED)
- README-derived repository descriptions

## Architecture

### Components
| Component | Type | Purpose |
|-----------|------|---------|
| `bin/blitz` | Bash | CLI entry point, command router |
| `bin/blitz-dispatch` | Bash | Queue manager, Kitty orchestrator, monitor loop |
| `bin/blitz-worker` | Bash | Per-tab lifecycle, runs pipeline, signals status |
| `bin/blitz-rewind` | Bash | Git history reconstruction wrapper |
| `bin/blitz-post-approve` | Bash | GitHub push + folder move |
| `lib/queue.sh` | Bash | Atomic queue operations with lock files |
| `lib/kitty-ipc.sh` | Bash | Kitty remote control abstraction |
| `lib/decompose.py` | Python | File analysis, commit clustering, date assignment |
| `lib/schedule.py` | Python | Work-schedule date snapping |
| `config/blitz.conf` | Config | Runtime parameters |

### Data Flow
```
Portfolio Dir -> queue.sh (init) -> blitz-dispatch (monitor loop)
  -> kitty-ipc.sh (spawn tabs) -> blitz-worker (run pipeline)
  -> .blitz-status flag file -> blitz-dispatch (detect review-ready)
  -> User approves -> blitz-rewind (decompose.py + schedule.py)
  -> blitz-post-approve (gh + code-buddy) -> next repo from queue
```

## Dependencies
- bash 4+
- Python 3.8+ (standard library only)
- git
- Kitty terminal (for parallel session management)
- GitHub CLI (`gh`) for repo creation and push
- Claude Code (for pipeline execution inside workers)
- Optional: `code-buddy` for folder management, `notify-send` for desktop notifications

## Configuration
All configuration via `config/blitz.conf` and environment variables:
- `BLITZ_MAX_PARALLEL`: concurrent sessions (default: 6)
- `BLITZ_POLL_INTERVAL`: monitor check frequency in seconds (default: 30)
- `BLITZ_GITHUB_USER`: GitHub username for repo creation
- `BLITZ_ARC_START` / `BLITZ_ARC_END`: learning-arc date range
- `BLITZ_SCHEDULE_*`: work window hour boundaries

## Target Users
Developers with a backlog of local projects who need to publish them to GitHub with realistic commit histories and contribution graph coverage.

## Success Metrics
- Process 20+ repos in a single blitz session
- Each repo gets 5-25 realistic backdated commits
- All commits fall within configured work schedule windows
- Zero manual git operations required per repo
