# Workflow

## Single Repo Workflow

```
1. Analyze    ./bin/blitz analyze /path/to/repo
   |          Review the JSON commit plan. Check dates and groupings.
   v
2. Rewind     ./bin/blitz rewind /path/to/repo
   |          Creates git history. Check with: cd repo && git log --oneline
   v
3. Ship       ./bin/blitz ship /path/to/repo
              Pushes to GitHub. Verify at https://github.com/user/repo
```

## Batch Workflow (Full Blitz)

```
1. Organize   Put repos in /portfolio/00-QUEUE/
   |
   v
2. Start      ./bin/blitz start /path/to/portfolio
   |          6 Kitty tabs spawn, each running a pipeline
   v
3. Monitor    Watch for [REVIEW READY] tabs (desktop notification fires too)
   |
   v
4. Approve    Dispatcher runs rewind + ship automatically on approval
   |
   v
5. Repeat     Next repo loads from queue until all processed
   |
   v
6. Done       blitz kill (or it exits automatically when queue is empty)
```

## Development Workflow

```
1. Edit code
2. Run shellcheck: shellcheck bin/* lib/*.sh
3. Run Python checks: python3 -m py_compile lib/*.py
4. Test with: ./bin/blitz analyze /path/to/test/repo
5. Run test suite: ./run-tests.sh
```
