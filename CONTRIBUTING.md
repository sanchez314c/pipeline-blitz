# Contributing

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a feature branch: `git checkout -b feat/your-feature`
4. Make changes
5. Run linting: `shellcheck bin/* lib/*.sh && python3 -m py_compile lib/*.py`
6. Run tests: `./run-tests.sh`
7. Commit with conventional commit messages
8. Push and open a pull request

## Code Style

- Bash: 2-space indent, shellcheck clean, quote all variables
- Python: standard library only, no external packages
- Paths must work on both Linux and macOS

## Commit Messages

Follow conventional commits:
- `feat:` new feature
- `fix:` bug fix
- `docs:` documentation only
- `test:` test additions or changes
- `chore:` maintenance, CI, build scripts

## Pull Requests

- One feature per PR
- Include a description of what changed and why
- Ensure shellcheck passes with zero warnings
- Add tests for new functionality
