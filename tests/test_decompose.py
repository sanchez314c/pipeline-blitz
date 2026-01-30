#!/usr/bin/env python3
"""Tests for lib/decompose.py"""

import os
import sys
import json
import tempfile
from pathlib import Path
from datetime import datetime

# Add lib/ to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))

from decompose import classify_file, scan_repo, cluster_commits, generate_commit_plan


class TestClassifyFile:
    def test_package_json_is_scaffold(self):
        assert classify_file('package.json') == 'scaffold'

    def test_tsconfig_is_scaffold(self):
        assert classify_file('tsconfig.json') == 'scaffold'

    def test_gitignore_is_scaffold(self):
        assert classify_file('.gitignore') == 'scaffold'

    def test_dockerfile_is_scaffold(self):
        assert classify_file('Dockerfile') == 'scaffold'

    def test_src_index_is_core(self):
        assert classify_file('src/index.ts') == 'core'

    def test_src_main_is_core(self):
        assert classify_file('src/main.py') == 'core'

    def test_lib_core_is_core(self):
        assert classify_file('lib/core.py') == 'core'

    def test_routes_is_api(self):
        assert classify_file('src/routes/users.ts') == 'api'

    def test_controllers_is_api(self):
        assert classify_file('src/controllers/auth.ts') == 'api'

    def test_models_is_api(self):
        assert classify_file('src/models/user.ts') == 'api'

    def test_components_is_ui(self):
        assert classify_file('src/components/Button.tsx') == 'ui'

    def test_pages_is_ui(self):
        assert classify_file('src/pages/Home.tsx') == 'ui'

    def test_css_file_is_ui(self):
        assert classify_file('src/styles/main.css') == 'ui'

    def test_test_dir_is_tests(self):
        assert classify_file('tests/test_main.py') == 'tests'

    def test_spec_file_is_tests(self):
        assert classify_file('src/utils.spec.ts') == 'tests'

    def test_readme_is_docs(self):
        assert classify_file('README.md') == 'docs'

    def test_license_is_docs(self):
        assert classify_file('LICENSE') == 'docs'

    def test_ci_workflow_is_polish(self):
        assert classify_file('.github/workflows/ci.yml') == 'polish'

    def test_unknown_file_is_features(self):
        assert classify_file('src/utils/helpers.ts') == 'features'


class TestScanRepo:
    def test_scan_empty_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            files = scan_repo(tmpdir)
            assert files == []

    def test_scan_finds_python_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'main.py')).write_text('print("hello")')
            files = scan_repo(tmpdir)
            assert len(files) == 1
            assert files[0]['path'] == 'main.py'

    def test_scan_skips_node_modules(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            nm = os.path.join(tmpdir, 'node_modules', 'pkg')
            os.makedirs(nm)
            Path(os.path.join(nm, 'index.js')).write_text('module.exports = {}')
            Path(os.path.join(tmpdir, 'app.js')).write_text('const x = 1')
            files = scan_repo(tmpdir)
            assert len(files) == 1
            assert files[0]['path'] == 'app.js'

    def test_scan_skips_git_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            gitdir = os.path.join(tmpdir, '.git')
            os.makedirs(gitdir)
            Path(os.path.join(gitdir, 'config')).write_text('[core]')
            Path(os.path.join(tmpdir, 'app.py')).write_text('x = 1')
            files = scan_repo(tmpdir)
            assert len(files) == 1

    def test_scan_returns_sorted_by_mtime(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            f1 = os.path.join(tmpdir, 'old.py')
            f2 = os.path.join(tmpdir, 'new.py')
            Path(f1).write_text('old')
            os.utime(f1, (1000000, 1000000))
            Path(f2).write_text('new')
            files = scan_repo(tmpdir)
            assert files[0]['path'] == 'old.py'
            assert files[1]['path'] == 'new.py'

    def test_scan_includes_role(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'package.json')).write_text('{}')
            files = scan_repo(tmpdir)
            assert files[0]['role'] == 'scaffold'


class TestClusterCommits:
    def test_single_role_single_commit(self):
        files = [
            {'path': 'a.py', 'mtime': 1000, 'role': 'core', 'size': 100},
            {'path': 'b.py', 'mtime': 1001, 'role': 'core', 'size': 200},
        ]
        commits = cluster_commits(files)
        assert len(commits) == 1
        assert commits[0]['role'] == 'core'
        assert len(commits[0]['files']) == 2

    def test_multiple_roles_multiple_commits(self):
        files = [
            {'path': 'package.json', 'mtime': 1000, 'role': 'scaffold', 'size': 50},
            {'path': 'src/main.py', 'mtime': 1001, 'role': 'core', 'size': 200},
            {'path': 'README.md', 'mtime': 1002, 'role': 'docs', 'size': 100},
        ]
        commits = cluster_commits(files)
        assert len(commits) == 3
        roles = [c['role'] for c in commits]
        assert 'scaffold' in roles
        assert 'core' in roles
        assert 'docs' in roles

    def test_commit_order_follows_role_order(self):
        files = [
            {'path': 'README.md', 'mtime': 1000, 'role': 'docs', 'size': 100},
            {'path': 'package.json', 'mtime': 1001, 'role': 'scaffold', 'size': 50},
        ]
        commits = cluster_commits(files)
        assert commits[0]['role'] == 'scaffold'
        assert commits[1]['role'] == 'docs'


class TestGenerateCommitPlan:
    def test_empty_repo_returns_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            plan = generate_commit_plan(tmpdir)
            assert 'error' in plan

    def test_plan_has_required_fields(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'main.py')).write_text('print("hello")')
            Path(os.path.join(tmpdir, 'README.md')).write_text('# Test')
            plan = generate_commit_plan(tmpdir)
            assert 'repo' in plan
            assert 'repo_path' in plan
            assert 'total_files' in plan
            assert 'total_commits' in plan
            assert 'commits' in plan

    def test_each_commit_has_required_fields(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'main.py')).write_text('print("hello")')
            plan = generate_commit_plan(tmpdir)
            for commit in plan['commits']:
                assert 'message' in commit
                assert 'files' in commit
                assert 'date' in commit
                assert 'file_count' in commit

    def test_plan_with_index_and_total(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'main.py')).write_text('print("hello")')
            plan = generate_commit_plan(tmpdir, project_index=3, total_projects=10)
            assert plan['total_commits'] >= 1

    def test_commit_count_capped(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create many files across many roles
            os.makedirs(os.path.join(tmpdir, 'src', 'components'))
            os.makedirs(os.path.join(tmpdir, 'src', 'routes'))
            os.makedirs(os.path.join(tmpdir, 'tests'))
            for i in range(50):
                Path(os.path.join(tmpdir, 'src', 'components', f'c{i}.tsx')).write_text(f'export default {i}')
            for i in range(20):
                Path(os.path.join(tmpdir, 'src', 'routes', f'r{i}.ts')).write_text(f'route {i}')
            for i in range(10):
                Path(os.path.join(tmpdir, 'tests', f'test_{i}.py')).write_text(f'test {i}')
            plan = generate_commit_plan(tmpdir)
            assert plan['total_commits'] <= 25

    def test_output_is_json_serializable(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(os.path.join(tmpdir, 'main.py')).write_text('x = 1')
            plan = generate_commit_plan(tmpdir)
            # Should not raise
            json.dumps(plan, default=str)
