#!/usr/bin/env python3
"""RIF-HOOK-001 / T-01: fixture-only SessionStart regression tests.

Run: python3 -E -B scripts/test_session_start.py
Requires Python 3.11+ and Bash on POSIX. No installs, provider calls or live
Claude session are involved. The shipped hook, validator and catalog are copied
into temporary directories; the source checkout is never modified by tests.
Core cases use the real validator. Skip cases alone use a marker executable to
prove Python was not invoked. Each subprocess has a ten-second timeout and an
allowlisted environment. This proves subprocess behaviour, not host integration.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOK = Path('.claude/hooks/session-start.sh')
REGISTERED_COMMAND = '"$CLAUDE_PROJECT_DIR"/.claude/hooks/session-start.sh'
TIMEOUT_SECONDS = 10


class SessionStartTests(unittest.TestCase):
    """TEST-01..09 map to FR-01..04 and AC-01..04 in RIF-HOOK-001."""

    @classmethod
    def setUpClass(cls) -> None:
        if os.name != 'posix':
            raise RuntimeError('SessionStart fixtures require POSIX and Bash')
        bash = shutil.which('bash')
        if bash is None:
            raise RuntimeError('Bash unavailable; hook tests cannot run')
        cls.bash = str(Path(bash).resolve())

    def setUp(self) -> None:
        self.temp = Path(self.enterContext(tempfile.TemporaryDirectory(
            prefix='rif-hook-fixtures-'
        )))
        self.project = self.temp / 'checkout with spaces'
        self.project.mkdir()
        for directory in ('.claude-plugin', 'plugins'):
            shutil.copytree(ROOT / directory, self.project / directory)
        for relative in (HOOK, Path('.claude/settings.json'), Path('scripts/validate.py')):
            destination = self.project / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            # Preserve the executable bit for the registered-command case.
            shutil.copy2(ROOT / relative, destination)
        self.bin = self.temp / 'bin'
        self.bin.mkdir()
        (self.bin / 'python3').symlink_to(Path(sys.executable).resolve())
        self.marker = self.temp / 'python-was-invoked'
        self.home = self.temp / 'home'
        self.home.mkdir()
        self.environment = {
            'PATH': str(self.bin),
            'HOME': str(self.home),
            'TMPDIR': str(self.temp),
            'LC_ALL': 'C',
            'CLAUDE_CODE_REMOTE': 'true',
            'CLAUDE_PROJECT_DIR': str(self.project),
        }

    def invoke(self, *, registered: bool = False) -> subprocess.CompletedProcess[str]:
        if registered:
            settings = json.loads((self.project / '.claude/settings.json').read_text())
            hooks = [hook for group in settings['hooks']['SessionStart']
                     for hook in group['hooks']]
            self.assertEqual(len(hooks), 1, 'Review changed SessionStart registration')
            self.assertEqual(hooks[0]['type'], 'command')
            command = hooks[0]['command']
            # Execute only this reviewed registration, never arbitrary config text.
            self.assertEqual(command, REGISTERED_COMMAND)
            argv = [self.bash, '--noprofile', '--norc', '-c', command]
        else:
            argv = [self.bash, '--noprofile', '--norc', str(self.project / HOOK)]
        result = subprocess.run(
            argv, cwd=self.temp, env=self.environment, capture_output=True,
            text=True, encoding='utf-8', timeout=TIMEOUT_SECONDS, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def assert_success(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertIn('session-start: Marketplace structure: OK (12 skills)', result.stdout)
        self.assertNotIn('FAILED', result.stdout)
        self.assertEqual(result.stderr, '')

    def assert_failure_reported(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertIn('scripts/validate.py FAILED', result.stdout)
        self.assertIn('AssertionError', result.stdout)
        self.assertIn('version', result.stdout)
        self.assertIn('continuing anyway so this session can fix it.', result.stdout)
        self.assertNotIn('Marketplace structure: OK', result.stdout)
        self.assertEqual(result.stderr, '')

    def break_version(self) -> None:
        path = self.project / 'plugins/rif-runtime/.claude-plugin/plugin.json'
        manifest = json.loads(path.read_text())
        self.assertNotEqual(manifest['version'], '0.0.0-fixture-mismatch')
        manifest['version'] = '0.0.0-fixture-mismatch'
        path.write_text(json.dumps(manifest))

    def watch_python(self) -> None:
        """Skip-only spy; never used in the real-validator success/failure cases."""
        python = self.bin / 'python3'
        python.unlink()
        python.write_text(
            '#!' + self.bash + '\n'
            + 'printf invoked > ' + shlex.quote(str(self.marker)) + '\nexit 97\n'
        )
        python.chmod(0o700)

    def test_01_valid_remote_catalog(self) -> None:
        """TEST-01 / FR-01,02: actual validator succeeds, hook exits zero."""
        self.assert_success(self.invoke())

    def test_02_invalid_catalog_reports_and_continues(self) -> None:
        """TEST-02 / FR-01,02: validation failure is not a session failure."""
        self.break_version()
        self.assert_failure_reported(self.invoke())

    def test_03_optimisation_cannot_false_pass(self) -> None:
        """TEST-03 / FR-03: PYTHONOPTIMIZE must not suppress real assertions."""
        self.break_version()
        self.environment['PYTHONOPTIMIZE'] = '1'
        self.assert_failure_reported(self.invoke())

    def test_04_registered_command_handles_spaces(self) -> None:
        """TEST-04 / FR-04: invoke the shipped settings command, not just Bash."""
        self.assertIn(' ', str(self.project))
        self.assert_success(self.invoke(registered=True))

    def test_05_non_remote_is_silent_without_python(self) -> None:
        """TEST-05 / FR-02: unset and false remote flags must skip execution."""
        self.watch_python()
        for flag in (None, 'false'):
            with self.subTest(remote=flag):
                if flag is None:
                    self.environment.pop('CLAUDE_CODE_REMOTE', None)
                else:
                    self.environment['CLAUDE_CODE_REMOTE'] = flag
                result = self.invoke()
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr, '')
                self.assertFalse(self.marker.exists(), 'Python executed in local session')

    def test_06_missing_directory_skips_python(self) -> None:
        """TEST-06 / FR-02: unreachable project is diagnosed before validation."""
        self.watch_python()
        self.environment['CLAUDE_PROJECT_DIR'] = str(self.temp / 'absent')
        result = self.invoke()
        self.assertIn('cannot enter the project directory; skipping', result.stdout)
        self.assertNotIn('Marketplace structure: OK', result.stdout)
        self.assertFalse(self.marker.exists(), 'Python executed after failed cd')

    def test_07_missing_python_is_diagnosed(self) -> None:
        """TEST-07 / FR-02: an empty controlled PATH cannot fall back to host Python."""
        (self.bin / 'python3').unlink()
        result = self.invoke()
        self.assertIn('python3 not on PATH; scripts/validate.py cannot run.', result.stdout)
        self.assertNotIn('Marketplace structure: OK', result.stdout)
        self.assertEqual(result.stderr, '')

    def test_08_missing_validator_skips_python(self) -> None:
        """TEST-08 / FR-02: missing script is diagnosed without invoking Python."""
        self.watch_python()
        (self.project / 'scripts/validate.py').unlink()
        result = self.invoke()
        self.assertIn('scripts/validate.py not found; skipping manifest validation.', result.stdout)
        self.assertNotIn('Marketplace structure: OK', result.stdout)
        self.assertEqual(result.stderr, '')
        self.assertFalse(self.marker.exists(), 'Python executed with no validator')

    def test_09_valid_catalog_with_optimisation(self) -> None:
        """TEST-09 / FR-03: optimisation protection preserves valid behaviour."""
        self.environment['PYTHONOPTIMIZE'] = '1'
        self.assert_success(self.invoke())


if __name__ == '__main__':
    unittest.main(verbosity=2)
