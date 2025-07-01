# API Reference

Pipeline Blitz is a CLI tool. There is no HTTP API. This documents the command-line interface and library functions.

## CLI Commands

### `blitz start [dir]`
Launch the full parallel pipeline on all repos in the QUEUE directory.
- `dir`: Path to portfolio directory containing `00-QUEUE/` subfolder. Falls back to `~/.code-buddy/config.json` portfolio_dir if omitted.

### `blitz rewind <path> [index] [total]`
Reconstruct git history for a single repository.
- `path`: Absolute path to the repository
- `index`: (optional) Project index in learning-arc ordering
- `total`: (optional) Total project count for arc calculation

### `blitz ship <path>`
Push repository to GitHub and move to shipped directory.
- `path`: Absolute path to the repository (must have .git initialized)

### `blitz analyze <path> [index] [total]`
Preview the commit decomposition plan without executing. Outputs JSON.
- `path`: Absolute path to the repository
- `index`: (optional) Project index for arc ordering
- `total`: (optional) Total project count

### `blitz status`
Show current blitz state (active workers, queue remaining, max parallel).

### `blitz kill`
Stop all blitz workers and clean up Kitty sessions and temp files.

### `blitz version`
Print version string.

## Library Functions

### queue.sh
- `queue_init <portfolio_dir> [queue_subdir]` -- Initialize queue from directory listing
- `queue_pop` -- Atomically remove and return first item
- `queue_peek` -- Return first item without removing
- `queue_len` -- Return queue length
- `queue_list` -- Print all queued items
- `queue_lock` / `queue_unlock` -- Lock file management

### kitty-ipc.sh
- `kitty_launch_window` -- Start new Kitty instance with blitz config
- `kitty_launch_tab <title> <cwd> <cmd>` -- Open new tab, return window ID
- `kitty_set_title <wid> <title>` -- Update tab title
- `kitty_send_text <wid> <text>` -- Send keystrokes to tab
- `kitty_get_text <wid>` -- Read tab buffer
- `kitty_close_tab <wid>` -- Close a tab
- `kitty_list_tabs` -- List all tabs with IDs and titles
- `kitty_kill_blitz` -- Kill all blitz Kitty instances and clean up

### decompose.py
- `classify_file(filepath)` -- Classify a file path into a role (scaffold, core, api, etc.)
- `scan_repo(repo_path)` -- Walk repo, collect file info with mtimes and roles
- `cluster_commits(files)` -- Group files into logical commit clusters by role
- `generate_commit_plan(repo_path, ...)` -- Full pipeline: scan, cluster, date-assign, output JSON

### schedule.py
- `is_work_hour(dt)` -- Check if datetime falls in a valid work window
- `snap_to_work_hour(dt)` -- Move datetime to nearest valid work window
- `generate_work_dates(start, end, count)` -- Generate N dates spread across range within work windows
- `snap_date(date_str)` -- Snap an ISO date string to work hours
