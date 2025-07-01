# Build and Compile

Pipeline Blitz has no build step. It runs directly from source as bash scripts and Python modules.

## Requirements

- bash 4+ (ships with Linux, install via Homebrew on macOS)
- Python 3.8+ (standard library only, no pip packages)
- git
- Kitty terminal (for parallel tab management)
- GitHub CLI `gh` (for repo creation and push)

## Verification

```bash
# Check all dependencies
bash --version | head -1
python3 --version
git --version
kitty --version
gh --version

# Validate bash scripts
shellcheck bin/* lib/*.sh

# Validate Python syntax
python3 -m py_compile lib/decompose.py
python3 -m py_compile lib/schedule.py
```

## Making Scripts Executable

```bash
chmod +x bin/blitz bin/blitz-dispatch bin/blitz-worker bin/blitz-rewind bin/blitz-post-approve
```

## No Compilation Needed

All code is interpreted. Bash scripts run via the system shell. Python files are imported or executed directly via `python3`. There is no transpilation, bundling, or artifact generation.
