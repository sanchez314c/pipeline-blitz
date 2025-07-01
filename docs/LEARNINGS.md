# Learnings

## Design Decisions

### Filesystem IPC over sockets
Workers communicate status to the dispatcher via simple flag files (`$REPO/.blitz-status`). This was chosen over Unix sockets or named pipes because it's dead simple, survives process crashes, and works without any IPC library.

### Lock files for queue atomicity
The queue uses `flock`-style lock files (write PID, check existence) rather than `flock` itself for portability between Linux and macOS. The timeout is 10 seconds before declaring a deadlock.

### Median mtime for commit dates
Each commit cluster's date is the median modification time of its files, not the earliest or latest. Median gives a more representative date for when the bulk of the work happened.

### Role-based commit clustering
Files are classified by role (scaffold, core, api, etc.) rather than by directory or modification time. This produces commits that tell a story: "set up the project, then built the core, then added the API, then the UI, then tests, then docs."

### Work schedule snapping
Commits are snapped to realistic work hours so the contribution graph doesn't show coding at 3 PM on a Tuesday when the developer only codes evenings and weekends. The schedule is configurable but defaults to Mon-Thu evenings and Fri-Sun all day.

## Known Limitations

- `readlink -f` requires GNU coreutils on macOS
- Kitty is the only supported terminal for parallel dispatch
- File mtimes can be unreliable if files were copied or extracted from archives
- The lock file approach has a small race window between checking existence and writing PID
