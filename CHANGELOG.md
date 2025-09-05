# Changelog

## [1.0.1] - 2026-04-05

### Added
- Full documentation suite (14 docs in docs/, 7 root files, 4 GitHub templates)
- Test suite: 55 pytest tests (test_decompose.py, test_schedule.py) + 13 bash tests
- run-source-linux.sh and run-tests.sh scripts
- CI workflow (.github/workflows/ci.yml)
- .editorconfig, AGENTS.md, SECURITY.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md

### Fixed
- Added set -eo pipefail / set -euo pipefail to all bash scripts
- Fixed shellcheck warnings: SC2116 (useless echo), SC2184 (unquoted unset), SC2002 (useless cat)
- Quoted all variable expansions to prevent word splitting on paths with spaces
- Fixed classify_file() role check order: polish patterns now checked before docs to prevent .github/workflows shadowing
- Safer kitty_kill_blitz: uses pgrep+kill per-PID instead of broad pkill -f
- Added safe parameter defaults (${1:-}) for scripts that handle missing args

## [1.0.0] - 2026-04-07

### Added
- Initial release
- Parallel pipeline dispatch (6 concurrent kitty tabs)
- Git-rewind: file mtime analysis, commit clustering, backdated commits
- Work-schedule date snapping (Mon-Thu evenings, Fri-Sun full days)
- Learning-arc ordering for project progression
- Post-approval automation (GitHub push + code-buddy move)
- Queue management with lock files
- Kitty IPC abstraction layer
- CLI: start, rewind, ship, analyze, status, kill
