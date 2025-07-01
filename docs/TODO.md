# TODO

## Planned

- [ ] Add `blitz resume` command to continue an interrupted session
- [ ] Support terminals other than Kitty (tmux, screen)
- [ ] Add `--dry-run` flag to `blitz rewind` for preview without git operations
- [ ] Add progress bar to dispatch monitor loop
- [ ] Config file loading from `config/blitz.conf` in dispatch (currently env vars only)

## Potential Improvements

- [ ] Replace lock file queue with SQLite for better atomicity
- [ ] Add `blitz log` command to view per-repo pipeline logs
- [ ] Support custom commit message templates
- [ ] Add `blitz verify` to check a repo's git history looks realistic
- [ ] macOS: detect and use greadlink if GNU coreutils available
