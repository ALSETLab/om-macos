"""Regression for escaped Windows paths and prefix-like placeholder usernames."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]
BACKSLASH = chr(92)


def windows_path(account, separator=BACKSLASH):
    return 'C:' + separator + 'Users' + separator + account + separator + 'project'


class PrivacyScanners(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.checkout = self.root / 'checkout'
        self.scripts = self.checkout / 'scripts'
        self.scripts.mkdir(parents=True)
        for name in ('verify-repository.py', 'audit-git-handoff.py'):
            shutil.copyfile(SOURCE / 'scripts' / name, self.scripts / name)

    def current_scan(self, content):
        (self.checkout / 'fixture.txt').write_text(content, encoding='utf-8')
        result = subprocess.run(
            [sys.executable, '-I', str(self.scripts / 'verify-repository.py')],
            capture_output=True, encoding='utf-8', check=False)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        return json.loads(result.stdout)

    def test_current_detects_raw_and_encoded_personal_paths(self):
        for separator in (BACKSLASH, '/', BACKSLASH * 2, '/' + BACKSLASH):
            for encode in (lambda x: x, json.dumps, lambda x: json.dumps(json.dumps(x))):
                with self.subTest(separator=repr(separator), encoding=encode):
                    report = self.current_scan(encode(windows_path('ExamplePerson', separator)))
                    self.assertEqual(report['status'], 'FAIL')
                    self.assertTrue(any('personal Windows path' in e for e in report['errors']))

    def test_current_does_not_exempt_placeholder_prefixes(self):
        for account in ('Public-Jane', 'Public.Jane', 'USER-A', 'runneradmin.old'):
            for encode in (lambda x: x, json.dumps):
                with self.subTest(account=account, encoding=encode):
                    report = self.current_scan(encode(windows_path(account)))
                    self.assertEqual(report['status'], 'FAIL')

    def test_current_preserves_exact_backslash_placeholders(self):
        for account in ('USER', 'Public', 'runneradmin'):
            for child in (True, False):
                path = windows_path(account)
                if not child:
                    path = path.rsplit(BACKSLASH, 1)[0]
                for encode in (lambda x: x, json.dumps):
                    with self.subTest(account=account, child=child, encoding=encode):
                        self.assertEqual(self.current_scan(encode(path))['status'], 'PASS')

    def git(self, *args):
        return subprocess.check_output(
            ['git', '-c', 'commit.gpgsign=false', '-c', 'tag.gpgsign=false',
             '-C', str(self.checkout), *args], stderr=subprocess.STDOUT)

    def test_history_detects_deleted_escaped_paths_and_prefixes(self):
        self.git('init', '-q')
        self.git('config', 'user.name', 'Scanner Test')
        self.git('config', 'user.email', 'scanner@example.invalid')
        self.git('config', 'core.autocrlf', 'false')
        self.git('config', 'core.hooksPath', str(self.root / 'no-hooks'))
        accounts = ('ExamplePerson', 'Public-Jane', 'Public.Jane', 'USER-A', 'runneradmin.old')
        fixtures = [json.dumps(windows_path(account)) for account in accounts]
        fixtures += [json.dumps(windows_path(account)) for account in ('USER', 'Public', 'runneradmin')]
        (self.checkout / 'fixture.txt').write_text('\n'.join(fixtures), encoding='utf-8')
        self.git('add', 'fixture.txt')
        self.git('commit', '-qm', 'Add synthetic scanner fixtures')
        self.git('rm', '-q', 'fixture.txt')
        self.git('commit', '-qm', 'Remove current fixtures; history still matters')
        report_path = self.root / 'history.json'
        subprocess.run([sys.executable, '-I', str(self.scripts / 'audit-git-handoff.py'),
                        '--repo', str(self.checkout), '--output', str(report_path)],
                       check=True, capture_output=True)
        report = json.loads(report_path.read_text(encoding='utf-8'))
        findings = [f for f in report['findings'] if f['category'] == 'personal-windows-path']
        self.assertEqual(report['status'], 'REVIEW_REQUIRED')
        self.assertEqual(len(findings), len(accounts))
        self.assertTrue(all(not f['in_head_tree'] for f in findings))
        self.assertNotIn(b'\r', report_path.read_bytes())


if __name__ == '__main__':
    unittest.main()
