#!/usr/bin/env python3
"""
decompose.py — Analyze a codebase and decompose it into logical backdated commits.

Walks all source files, reads their modification times, clusters them into
logical commit groups (scaffold, core, api, ui, tests, docs), and assigns
dates based on when the code was actually written.

Usage:
  python3 decompose.py /path/to/repo                          # analyze and output JSON
  python3 decompose.py /path/to/repo --index 5 --total 28     # with learning-arc ordering
  python3 decompose.py /path/to/repo --start 2025-07-01 --end 2026-04-07  # date range override
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

# Import schedule.py from same directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schedule import snap_to_work_hour, generate_work_dates


# Directories to skip
SKIP_DIRS = {
    'node_modules', '.git', 'dist', 'build', '.next', 'venv', '__pycache__',
    '.cache', '.parcel-cache', '.turbo', 'coverage', '.nyc_output',
    'archive', '.blitz-review-ready', 'egg-info'
}

# File extensions to track
SOURCE_EXTS = {
    '.ts', '.tsx', '.js', '.jsx', '.py', '.go', '.rs', '.swift',
    '.html', '.css', '.scss', '.vue', '.svelte', '.sh', '.bash',
    '.json', '.yaml', '.yml', '.toml', '.md', '.sql'
}

# File role classification
ROLE_PATTERNS = {
    'scaffold': [
        r'package\.json$', r'tsconfig.*\.json$', r'\.gitignore$',
        r'\.editorconfig$', r'vite\.config', r'next\.config',
        r'webpack\.config', r'babel\.config', r'\.eslintrc',
        r'Cargo\.toml$', r'pyproject\.toml$', r'setup\.py$',
        r'Makefile$', r'Dockerfile$', r'docker-compose'
    ],
    'core': [
        r'src/(main|index|app|server|engine|core)',
        r'lib/(main|index|core)', r'__main__\.py$',
    ],
    'api': [
        r'(routes?|api|controllers?|handlers?|endpoints?|services?)/',
        r'(models?|schemas?|types?)/', r'database', r'prisma',
        r'drizzle', r'migrations?/'
    ],
    'ui': [
        r'(components?|pages?|views?|layouts?|screens?)/',
        r'(styles?|css|theme)/', r'\.css$', r'\.scss$',
        r'(assets?|images?|icons?|fonts?)/', r'public/'
    ],
    'tests': [
        r'tests?/', r'__tests__/', r'\.test\.[jt]sx?$',
        r'\.spec\.[jt]sx?$', r'test_.*\.py$', r'conftest\.py$'
    ],
    'docs': [
        r'README', r'LICENSE', r'CHANGELOG', r'CONTRIBUTING',
        r'SECURITY', r'CODE_OF_CONDUCT', r'CLAUDE\.md',
        r'docs/', r'\.github/'
    ],
    'polish': [
        r'\.github/workflows', r'ci\.yml$', r'run-source',
        r'install\.sh$', r'AGENTS\.md$', r'VERSION_MAP'
    ]
}


def classify_file(filepath):
    """Classify a file into a role based on its path.

    Check order matters: more specific roles (polish) are checked before
    general roles (docs) to prevent broad patterns from shadowing specific ones.
    """
    rel = filepath.replace('\\', '/')

    # Check in specificity order: polish before docs to avoid .github/ shadowing
    check_order = ['scaffold', 'core', 'api', 'ui', 'tests', 'polish', 'docs']
    for role in check_order:
        if role not in ROLE_PATTERNS:
            continue
        for pattern in ROLE_PATTERNS[role]:
            if re.search(pattern, rel, re.IGNORECASE):
                return role

    # Fallback: classify by directory depth and extension
    parts = Path(rel).parts
    ext = Path(rel).suffix

    if len(parts) <= 2 and ext in {'.json', '.toml', '.yaml', '.yml'}:
        return 'scaffold'
    if ext in {'.css', '.scss', '.html'}:
        return 'ui'
    if ext in {'.md'}:
        return 'docs'

    return 'features'


def scan_repo(repo_path):
    """Walk repo and collect file info."""
    files = []
    repo_path = os.path.abspath(repo_path)

    for root, dirs, filenames in os.walk(repo_path):
        # Prune skip dirs
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for fname in filenames:
            fpath = os.path.join(root, fname)
            ext = os.path.splitext(fname)[1].lower()

            if ext not in SOURCE_EXTS:
                continue

            try:
                mtime = os.path.getmtime(fpath)
                rel_path = os.path.relpath(fpath, repo_path)
                role = classify_file(rel_path)
                files.append({
                    'path': rel_path,
                    'mtime': mtime,
                    'mtime_dt': datetime.fromtimestamp(mtime).isoformat(),
                    'role': role,
                    'size': os.path.getsize(fpath)
                })
            except (OSError, ValueError):
                continue

    return sorted(files, key=lambda f: f['mtime'])


def cluster_commits(files):
    """Group files into logical commit clusters."""
    # Group by role
    groups = defaultdict(list)
    for f in files:
        groups[f['role']].append(f)

    # Order roles in natural build sequence
    role_order = ['scaffold', 'core', 'api', 'features', 'ui', 'tests', 'docs', 'polish']

    commits = []
    for role in role_order:
        if role not in groups:
            continue

        role_files = groups[role]

        # Large groups get split into sub-commits
        if len(role_files) > 20:
            # Split by subdirectory
            sub_groups = defaultdict(list)
            for f in role_files:
                parts = Path(f['path']).parts
                key = parts[0] if len(parts) > 1 else 'root'
                sub_groups[key].append(f)

            for sub_key, sub_files in sorted(sub_groups.items()):
                mtimes = [f['mtime'] for f in sub_files]
                median_mtime = sorted(mtimes)[len(mtimes) // 2]
                commits.append({
                    'role': role,
                    'sub': sub_key,
                    'files': [f['path'] for f in sub_files],
                    'date': datetime.fromtimestamp(median_mtime),
                    'file_count': len(sub_files)
                })
        else:
            mtimes = [f['mtime'] for f in role_files]
            median_mtime = sorted(mtimes)[len(mtimes) // 2]
            commits.append({
                'role': role,
                'sub': None,
                'files': [f['path'] for f in role_files],
                'date': datetime.fromtimestamp(median_mtime),
                'file_count': len(role_files)
            })

    return commits


# Commit message templates
COMMIT_MESSAGES = {
    'scaffold': 'feat: initial project scaffold and configuration',
    'core': 'feat: implement core application logic',
    'api': 'feat: add API routes and data layer',
    'features': 'feat: implement feature modules',
    'ui': 'feat: build UI components and styling',
    'tests': 'test: add test suite',
    'docs': 'docs: add documentation and license',
    'polish': 'chore: CI, build scripts, and final polish'
}


def generate_commit_plan(repo_path, project_index=None, total_projects=None,
                          start_date=None, end_date=None):
    """Generate the full commit plan for a repo."""
    files = scan_repo(repo_path)

    if not files:
        return {'error': 'No source files found', 'repo': repo_path}

    commits = cluster_commits(files)

    # Cap commit count
    file_count = len(files)
    max_commits = min(25, max(5, file_count // 15))
    if len(commits) > max_commits:
        # Merge smallest commits
        commits.sort(key=lambda c: c['file_count'])
        while len(commits) > max_commits:
            smallest = commits.pop(0)
            # Merge into the commit with the closest date
            best_match = min(commits, key=lambda c: abs((c['date'] - smallest['date']).total_seconds()))
            best_match['files'].extend(smallest['files'])
            best_match['file_count'] += smallest['file_count']

    # Sort by date
    commits.sort(key=lambda c: c['date'])

    # Apply learning-arc date adjustment if project ordering provided
    if project_index is not None and total_projects is not None:
        s = start_date or '2025-07-01'
        e = end_date or datetime.now().strftime('%Y-%m-%d')
        arc_dates = generate_work_dates(s, e, len(commits))

        # Offset based on project index
        # Earlier projects get earlier dates
        fraction = project_index / max(total_projects - 1, 1)
        for i, commit in enumerate(commits):
            # Blend between actual mtime and arc-assigned date
            commit['date'] = arc_dates[i]
    else:
        # Just snap existing dates to work hours
        for commit in commits:
            commit['date'] = snap_to_work_hour(commit['date'])

    # Generate output
    plan = {
        'repo': os.path.basename(repo_path),
        'repo_path': repo_path,
        'total_files': len(files),
        'total_commits': len(commits),
        'commits': []
    }

    for commit in commits:
        role = commit['role']
        sub = commit['sub']

        if sub and sub != 'root':
            msg = f"{COMMIT_MESSAGES.get(role, 'feat: add ' + role)} ({sub})"
        else:
            msg = COMMIT_MESSAGES.get(role, f'feat: add {role}')

        plan['commits'].append({
            'message': msg,
            'files': commit['files'],
            'date': commit['date'].isoformat(),
            'file_count': commit['file_count']
        })

    return plan


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Decompose a repo into backdated commits')
    parser.add_argument('repo', help='Path to repository')
    parser.add_argument('--index', type=int, help='Project index in learning arc')
    parser.add_argument('--total', type=int, help='Total project count')
    parser.add_argument('--start', default='2025-07-01', help='Arc start date')
    parser.add_argument('--end', default=None, help='Arc end date (default: today)')
    parser.add_argument('--dry-run', action='store_true', help='Show plan without executing')

    args = parser.parse_args()

    plan = generate_commit_plan(
        args.repo,
        project_index=args.index,
        total_projects=args.total,
        start_date=args.start,
        end_date=args.end
    )

    print(json.dumps(plan, indent=2, default=str))
