"""Run the pinned Linux x64 Gitleaks release against the current Git worktree."""

import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import tempfile
import urllib.request


class ScanBlocked(Exception):
    """Fixed, safe reason for an incomplete scan."""


VERSION = '8.30.1'
ASSET = f'gitleaks_{VERSION}_linux_x64.tar.gz'
URL = f'https://github.com/gitleaks/gitleaks/releases/download/v{VERSION}/{ASSET}'
SHA256 = '551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb'
CACHE = Path('.kotlin/tools') / ASSET
REPORT = Path('build/reports/secret-scan/report.json')


def prepare_scanner(work, offline):
    if (platform.system(), platform.machine()) != ('Linux', 'x86_64'):
        raise ScanBlocked('unsupported platform')
    if CACHE.is_file():
        with CACHE.open('rb') as cached:
            archive = cached.read(16 * 1024 * 1024)
    elif offline:
        raise ScanBlocked('missing offline scanner')
    else:
        with urllib.request.urlopen(URL, timeout=30) as response:
            archive = response.read(16 * 1024 * 1024)
    if hashlib.sha256(archive).hexdigest() != SHA256:
        raise ScanBlocked('checksum mismatch')
    if not CACHE.exists():
        download = work / ASSET
        download.write_bytes(archive)
        download.replace(CACHE)
    # Execute only the verified member, never a pre-existing executable or an archive path.
    binary = work / 'gitleaks'
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as package:
        binary.write_bytes(package.extractfile('gitleaks').read())
    binary.chmod(0o700)
    return binary


def snapshot(target):
    # Hard links avoid copying file contents to disk. Git metadata and ignored local
    # files are outside this worktree scan. Include new files before they are staged.
    paths = subprocess.check_output(
        ['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '--deduplicate'],
        stderr=subprocess.DEVNULL, timeout=30,
    )
    count = 0
    for name in paths.split(b'\0'):
        if not name:
            continue
        path = Path(os.fsdecode(name))
        if path.resolve() != path.absolute() or not path.is_file():
            raise ScanBlocked('unsupported worktree entry')
        link = target / path
        link.parent.mkdir(parents=True, exist_ok=True)
        os.link(path, link, follow_symlinks=False)
        count += 1
    if not count:
        raise ScanBlocked('no files to scan')
    return count


def scan(work, offline):
    binary = prepare_scanner(work, offline)
    files = snapshot(work / 'source')
    # Explicit defaults and a private working directory prevent worktree overrides.
    (work / 'rules.toml').write_text('[extend]\nuseDefault = true\n')
    result = subprocess.run(
        [binary, 'dir', '--config', 'rules.toml', '--ignore-gitleaks-allow',
         '--gitleaks-ignore-path', '.', '--redact=100', '--no-banner', '--no-color',
         '--log-level', 'error', '--exit-code', '13', '--report-format', 'json',
         '--report-path', '-', 'source'],
        cwd=work, env={}, capture_output=True, timeout=120,
    )
    if result.returncode not in (0, 13) or result.stderr:
        raise ScanBlocked('scanner error')
    findings = json.loads(result.stdout)
    if not isinstance(findings, list) or bool(findings) != (result.returncode == 13):
        raise ScanBlocked('invalid report')
    return {'status': 'FAILED' if findings else 'PASSED', 'files': files, 'findings': len(findings)}


def main():
    report = {'scanner': 'gitleaks', 'version': VERSION, 'status': 'BLOCKED'}
    if REPORT.parent.resolve() != REPORT.parent.absolute():
        return 2
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.unlink(missing_ok=True)
    try:
        if CACHE.parent.resolve() != CACHE.parent.absolute() or CACHE.is_symlink():
            raise ScanBlocked('invalid cache location')
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=CACHE.parent) as temp:
            report.update(scan(Path(temp).resolve(), '--offline' in sys.argv))
    except ScanBlocked as error:
        report['reason'] = str(error)
    except (OSError, ValueError, http.client.HTTPException, subprocess.SubprocessError, tarfile.TarError):
        report['reason'] = 'scanner, download or worktree unavailable'
    with REPORT.open('x') as output:
        json.dump(report, output)
    print(f"Gitleaks {VERSION} {report['status']} — {REPORT}")
    return {'PASSED': 0, 'FAILED': 1, 'BLOCKED': 2}[report['status']]


if __name__ == '__main__':
    sys.exit(main())
