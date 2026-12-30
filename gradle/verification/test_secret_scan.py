"""Offline gate tests. Run after the first successful Gitleaks download."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCANNER = ROOT / 'gradle/verification/secret_scan.py'
ARCHIVE = Path('.kotlin/tools/gitleaks_8.30.1_linux_x64.tar.gz')
REPORT = Path('build/reports/secret-scan/report.json')


class SecretScanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT / '.kotlin')
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        subprocess.run(['git', 'init', '-q'], cwd=self.repo, check=True)
        (self.repo / '.gitignore').write_text('.kotlin/\n')
        (self.repo / ARCHIVE).parent.mkdir(parents=True)
        shutil.copyfile(ROOT / ARCHIVE, self.repo / ARCHIVE)
        (self.repo / 'example.txt').write_text('ordinary text\n')
        subprocess.run(['git', 'add', '.'], cwd=self.repo, check=True)

    def scan(self, status, code, forbidden=''):
        result = subprocess.run([sys.executable, SCANNER, '--offline'], cwd=self.repo,
                                capture_output=True, timeout=60)
        self.assertEqual(code, result.returncode)
        raw = (self.repo / REPORT).read_bytes()
        if forbidden:
            self.assertFalse(forbidden.encode() in raw + result.stdout + result.stderr)
        report = json.loads(raw)
        self.assertEqual(status, report['status'])
        return report

    def test_scans_current_tracked_and_new_files_without_persisting_matches(self):
        self.assertEqual(0, self.scan('PASSED', 0)['findings'])
        synthetic = 'ghp_' + 'AbC9dEf7GhJ3' * 3
        # A local rule file must not replace the pinned scanner's built-in rules.
        (self.repo / '.gitleaks.toml').write_text('invalid config {')
        for name in ['example.txt', 'new.txt']:
            path = self.repo / name
            path.write_text(f'token = "{synthetic}" # gitleaks:allow\n')
            self.assertGreater(self.scan('FAILED', 1, synthetic)['findings'], 0)
            path.write_text('ordinary text\n')

    def test_invalid_or_missing_scanner_replaces_stale_success(self):
        self.scan('PASSED', 0)
        cache = self.repo / ARCHIVE
        cache.write_bytes(b'wrong checksum')
        self.scan('BLOCKED', 2)
        cache.unlink()
        self.scan('BLOCKED', 2)

    def test_symlink_is_never_followed(self):
        (self.repo / 'link.txt').symlink_to('example.txt')
        self.scan('BLOCKED', 2)


if __name__ == '__main__':
    unittest.main()
