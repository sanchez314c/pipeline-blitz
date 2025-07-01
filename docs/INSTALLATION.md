# Installation

## Prerequisites

| Tool | Version | Check |
|------|---------|-------|
| bash | 4+ | `bash --version` |
| Python | 3.8+ | `python3 --version` |
| git | any | `git --version` |
| Kitty | any | `kitty --version` |
| GitHub CLI | any | `gh --version` |

## Install

```bash
git clone https://github.com/sanchez314c/pipeline-blitz.git
cd pipeline-blitz
chmod +x bin/*
```

## Add to PATH

```bash
# Option 1: Symlink
ln -s "$(pwd)/bin/blitz" ~/bin/blitz

# Option 2: PATH export
echo "export PATH=\"$(pwd)/bin:\$PATH\"" >> ~/.bashrc
source ~/.bashrc
```

## Verify

```bash
blitz version
blitz help
```

## GitHub Authentication

```bash
gh auth login
gh auth status
```

## Configuration

Edit `config/blitz.conf` to set your GitHub username and scheduling preferences:

```bash
BLITZ_GITHUB_USER=yourusername
BLITZ_MAX_PARALLEL=6
```
