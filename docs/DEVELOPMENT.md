# Development Guide

## Project Structure

```
pipeline-blitz/
  bin/              CLI executables (bash)
  lib/              Shared libraries (bash + python)
  config/           Configuration files
  tests/            Test suite
  docs/             Documentation
  resources/        Static resources
```

## Conventions

- Bash scripts: 2-space indent, shellcheck clean
- Python: standard library only, no external packages
- All file paths must work on both Linux and macOS
- Commit messages follow conventional commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`)
- Keep bin/ scripts thin. Business logic goes in lib/.

## Adding a New Command

1. Add a new case to `bin/blitz` in the case statement
2. Create the handler script in `bin/` with executable permissions
3. Source any needed libraries from `lib/`
4. Update `bin/blitz` help text

## Testing

```bash
# Run all tests
./run-tests.sh

# Run shellcheck
shellcheck bin/* lib/*.sh

# Run Python tests
python3 -m pytest tests/ -v

# Test decompose output on a sample repo
./bin/blitz analyze /path/to/any/repo
```

## Debugging

- Set `BLITZ_POLL_INTERVAL=5` for faster status polling during development
- Set `BLITZ_MAX_PARALLEL=1` to test single-worker behavior
- Check `/tmp/blitz-state.json` for current session state
- Check `$REPO/.blitz-status` for individual repo status
