import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'dot_local/bin/executable_gws-personal'


class GwsPersonalTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.cwd = self.home / 'project' / 'subdir'
        self.cwd.mkdir(parents=True)
        stub = self.home / 'gws'
        stub.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
Path(os.environ['HOME'], 'called').touch()
print(json.dumps([os.getcwd(), sys.argv[1:], os.environ['GOOGLE_WORKSPACE_CLI_CONFIG_DIR'],
                  os.environ['GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND'],
                  os.environ['GOOGLE_APPLICATION_CREDENTIALS']]))
""")
        stub.chmod(0o700)

    def run_personal(self, **env):
        return subprocess.run(
            [str(SCRIPT), 'drive', 'file with spaces', ''], cwd=self.cwd,
            env={'HOME': str(self.home), 'PATH': f"{self.home}:{os.environ['PATH']}", **env},
            capture_output=True, text=True, timeout=5)

    def test_isolates_credentials_and_preserves_invocation(self):
        result = self.run_personal(GOOGLE_WORKSPACE_CLI_CONFIG_DIR='other',
                                   GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND='keyring')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            str(self.cwd), ['drive', 'file with spaces', ''],
            str(self.home / '.config/gws-personal'), 'file', '/dev/null'])

    def assert_blocked(self, **env):
        result = self.run_personal(**env)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.home / 'called').exists())
        self.assertNotIn('dummy-value', result.stdout + result.stderr)

    def test_rejects_inherited_credentials(self):
        for name in ('GOOGLE_WORKSPACE_CLI_TOKEN', 'GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE',
                     'GOOGLE_WORKSPACE_CLI_CLIENT_ID', 'GOOGLE_WORKSPACE_CLI_CLIENT_SECRET',
                     'GOOGLE_APPLICATION_CREDENTIALS'):
            with self.subTest(name=name):
                self.assert_blocked(**{name: 'dummy-value'})

    def test_rejects_dotenv_in_current_or_parent_directory(self):
        for directory in (self.cwd, self.cwd.parent, self.home):
            with self.subTest(directory=directory):
                dotenv = directory / '.env'
                dotenv.write_text('GOOGLE_WORKSPACE_CLI_TOKEN=dummy-value\n')
                self.assert_blocked()
                dotenv.unlink()
