# Quick Start

## 1. Clone and set up

```bash
git clone https://github.com/sanchez314c/pipeline-blitz.git
cd pipeline-blitz
chmod +x bin/*
```

## 2. Preview what git-rewind would do

```bash
./bin/blitz analyze /path/to/your/repo
```

This outputs a JSON commit plan showing how files would be grouped and dated. No changes are made.

## 3. Rewind a single repo

```bash
./bin/blitz rewind /path/to/your/repo
```

This wipes any existing `.git` directory, creates a fresh repo, and builds a realistic commit history from file timestamps.

## 4. Ship to GitHub

```bash
./bin/blitz ship /path/to/your/repo
```

Creates a GitHub repo (or force-pushes to an existing one) and optionally moves the folder via `code-buddy`.

## 5. Run the full blitz (batch mode)

```bash
./bin/blitz start /path/to/your/portfolio
```

This spawns 6 parallel Kitty tabs, each processing a repo from the `00-QUEUE/` subdirectory. Repos signal when they're ready for review. Approve them, and they get rewound and shipped automatically.
