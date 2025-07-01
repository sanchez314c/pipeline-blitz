# FAQ

## What does "git rewind" actually do?
It reads file modification timestamps from your filesystem, groups files into logical commit clusters (scaffold, core, api, ui, tests, docs), and creates real git commits with backdated author/committer dates. The result is a git history that reflects when you actually wrote the code instead of one giant "initial commit."

## Does it modify my source files?
No. Git rewind only initializes a `.git` directory and creates commits. Your source files are not changed.

## What if my file timestamps are wrong?
The timestamps come from `os.path.getmtime()`. If you copied files or extracted an archive, timestamps may not reflect when you wrote the code. In that case, use `--index` and `--total` flags to assign dates from the learning-arc range instead of relying on mtimes.

## Can I use this without Kitty terminal?
The parallel dispatch (`blitz start`) requires Kitty for tab management. But `blitz rewind`, `blitz ship`, and `blitz analyze` work in any terminal.

## How many commits does it create per repo?
Between 5 and 25, depending on the number of source files. The formula caps at `min(25, max(5, file_count / 15))`. Small repos get fewer commits, large ones get more.

## Does it push to GitHub automatically?
Only when you run `blitz ship` or approve a repo during `blitz start`. The analyze and rewind commands are local-only.

## What happens if a worker fails?
The worker writes `FAILED` to `$REPO/.blitz-status`. The dispatcher detects this and updates the tab title to `[FAILED]`. The next repo in the queue is not affected.

## Can I run this on macOS?
Yes. All paths use `readlink -f` which requires GNU coreutils on macOS (`brew install coreutils`). Python and bash should work as-is.

## What's the learning-arc ordering?
When processing many repos from a learning journey, you can assign each repo an index and total count. Earlier projects get earlier dates in the arc range, so your GitHub contribution graph shows a natural progression from beginner to advanced.
