# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | Yes       |

## Reporting a Vulnerability

If you discover a security vulnerability, please report it responsibly:

1. Do NOT open a public issue
2. Email the maintainer directly
3. Include a description of the vulnerability and steps to reproduce
4. Allow reasonable time for a fix before public disclosure

## Security Considerations

Pipeline Blitz executes shell commands and Python scripts. Be aware of:

- **Command injection**: Repo paths are passed to shell commands. Paths with special characters could be exploited. All paths are quoted in the codebase.
- **Git operations**: `blitz rewind` wipes and reinitializes `.git` directories. This is destructive and intentional.
- **GitHub push**: `blitz ship` can force-push to existing repos. This overwrites remote history.
- **Temp files**: Queue and state files are written to `/tmp/`. Other users on the system could potentially read or modify them.
- **No authentication**: There is no access control. Anyone who can run the binary can execute all operations.

## Hardening

- Run Pipeline Blitz only on trusted repo paths
- Ensure `/tmp/` has appropriate permissions
- Review commit plans with `blitz analyze` before running `blitz rewind`
- Verify `gh auth status` shows the correct account before shipping
