# Pipeline Blitz

Clear your entire repo queue in one session. Run pipelines on 6 repos simultaneously, reconstruct git history with backdated commits, and ship everything to GitHub.

Built for developers who built a lot of things locally and need to get them all published with realistic commit histories.

## What It Does

1. **Parallel Pipelines** — Spawns 6 Kitty terminal tabs, each running an autonomous code pipeline on a different repo. Assembly line.
2. **Git Rewind** — Analyzes file modification timestamps and reconstructs a realistic commit history. Your GitHub contribution graph reflects when you actually wrote the code.
3. **Auto Ship** — Creates GitHub repos, pushes with backdated history, and moves folders to your shipped directory.

## Quick Start

```bash
git clone https://github.com/sanchez314c/pipeline-blitz.git
cd pipeline-blitz

# Preview what git-rewind would do for a repo
./bin/blitz analyze /path/to/your/repo

# Rewind a single repo's git history
./bin/blitz rewind /path/to/your/repo

# Ship a single repo to GitHub
./bin/blitz ship /path/to/your/repo

# Launch the full blitz (6 parallel pipelines)
./bin/blitz start /path/to/your/portfolio
```

## How Git Rewind Works

Your files have modification timestamps showing when you actually wrote them. Git-rewind reads those timestamps and creates commits that reflect reality.

A 30,000 LOC project doesn't get one "initial commit." It gets 8-15 commits:

```
2025-09-12  feat: initial project scaffold and configuration
2025-09-14  feat: implement core application logic
2025-09-18  feat: add API routes and data layer
2025-09-22  feat: build UI components and styling
2025-09-25  feat: implement feature modules
2025-09-28  test: add test suite
2025-10-01  docs: add documentation and license
2025-10-03  chore: CI, build scripts, and final polish
```

Dates are snapped to your actual work schedule so they look natural. No commits at 3 PM on a Tuesday if you only code evenings and weekends.

## The Blitz Flow

```
28 repos in QUEUE
  |
  v
blitz start
  |
  ├── Tab 1: repo-a (pipeline running)
  ├── Tab 2: repo-b (pipeline running)
  ├── Tab 3: repo-c (pipeline running)
  ├── Tab 4: repo-d [REVIEW READY]  <-- you check this one
  ├── Tab 5: repo-e (pipeline running)
  └── Tab 6: repo-f (pipeline running)
  |
  v
You approve repo-d → git-rewind → push to GitHub → next repo loads
  |
  v
0 repos in QUEUE. All on GitHub. Contribution graph filled.
```

## Requirements

- bash 4+
- Python 3.8+
- git
- Kitty terminal (for parallel sessions)
- GitHub CLI (`gh`) for repo creation
- Claude Code (for pipeline execution)

## Configuration

Edit `config/blitz.conf`:

```bash
BLITZ_MAX_PARALLEL=6          # parallel sessions
BLITZ_GITHUB_USER=yourname    # GitHub username
BLITZ_ARC_START=2025-07-01    # when you started coding
BLITZ_ARC_END=2026-04-07      # today
```

## Integration

- **code-buddy**: `code-buddy move` handles folder transitions
- **repopipeline**: Launched as-is inside each worker tab
- Works with any portfolio structure that uses staged folders

## License

MIT
