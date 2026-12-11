#!/usr/bin/env python3
"""Export an annotated-tag source snapshot and verify every byte/mode.

Creates a new external directory only. Does not change Git, publish or send.
"""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import tarfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', required=True, help='Existing annotated tag name')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.output.resolve()
    if output == root or root in output.parents:
        raise SystemExit('Export outside the source checkout')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', args.ref):
        raise SystemExit('Use a simple explicit tag name')
    def git(*parts):
        return subprocess.check_output(['git', '-C', str(root), *parts])
    ref = 'refs/tags/' + args.ref
    if git('cat-file', '-t', ref).strip() != b'tag':
        raise SystemExit('An annotated tag is required')
    commit = git('rev-parse', ref + '^{commit}').decode().strip()
    tree = git('rev-parse', commit + '^{tree}').decode().strip()
    files = {}
    for entry in git('ls-tree', '-rz', commit).split(b'\0'):
        if not entry:
            continue
        metadata, path = entry.split(b'\t', 1)
        mode, kind, oid = metadata.decode().split()
        path = path.decode()
        if kind != 'blob' or mode not in ('100644', '100755'):
            raise SystemExit('Only regular source/evidence files are allowed: ' + path)
        files[path] = {'mode': int(mode, 8) & 0o777, 'object': oid}
    batch = subprocess.Popen(['git', '-C', str(root), 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for path, record in files.items():
        batch.stdin.write((record['object'] + '\n').encode()); batch.stdin.flush()
        header = batch.stdout.readline().decode().split()
        if len(header) != 3 or header[0] != record['object'] or header[1] != 'blob':
            raise RuntimeError('Unexpected object header')
        data = batch.stdout.read(int(header[2]))
        if len(data) != int(header[2]) or batch.stdout.read(1) != b'\n':
            raise RuntimeError('Incomplete blob')
        data.decode('utf-8')  # The review snapshot intentionally contains text only.
        record['sha256'] = sha(data)
    batch.stdin.close()
    if batch.wait() != 0:
        raise RuntimeError('Git object reader failed')
    manifest_name = 'provenance/SHA256SUMS.txt'
    manifest = git('show', commit + ':' + manifest_name)
    checksums = {}
    for line in manifest.decode().splitlines():
        digest, path = line.split('  ', 1)
        if not re.fullmatch('[0-9a-f]{64}', digest) or path in checksums:
            raise RuntimeError('Malformed or duplicate checksum entry')
        checksums[path] = digest
    if set(checksums) != set(files) - {manifest_name}:
        raise RuntimeError('Active manifest does not cover exactly the tracked files')
    if any(files[path]['sha256'] != digest for path, digest in checksums.items()):
        raise RuntimeError('Manifest differs from tagged Git bytes')
    prefix = 'om-macos-' + args.ref + '/'
    raw = git('-c', 'tar.umask=0022', 'archive', '--format=tar', '--prefix=' + prefix, commit)
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        for member in archive.getmembers():
            if member.isdir():
                if member.name != prefix.rstrip('/') and not member.name.startswith(prefix):
                    raise RuntimeError('Archive directory escaped its prefix')
                continue
            if not member.name.startswith(prefix):
                raise RuntimeError('Archive escaped its prefix')
            path = member.name[len(prefix):]
            if not member.isfile() or path not in files or path in seen:
                raise RuntimeError('Unexpected or duplicate archive entry')
            if member.mode != files[path]['mode'] or sha(archive.extractfile(member).read()) != files[path]['sha256']:
                raise RuntimeError('Archive differs from Git byte/mode inventory')
            seen.add(path)
    if seen != set(files):
        raise RuntimeError('Archive coverage differs from Git')
    output.mkdir(parents=False, exist_ok=False)
    archive_name = prefix.rstrip('/') + '.tar.gz'
    with (output/archive_name).open('wb') as destination:
        with gzip.GzipFile(filename='', mode='wb', fileobj=destination, mtime=0) as compressed:
            compressed.write(raw)
    receipt = {
        'status': 'VERIFIED_TRACKED_TREE_ARCHIVE',
        'repository': 'https://github.com/ALSETLab/om-macos',
        'tag': args.ref, 'tag_object': git('rev-parse', ref).decode().strip(),
        'tag_is_cryptographically_signed': b'-----BEGIN PGP SIGNATURE-----' in git('cat-file', 'tag', ref) or b'-----BEGIN SSH SIGNATURE-----' in git('cat-file', 'tag', ref),
        'commit': commit, 'tree': tree, 'archive': archive_name,
        'archive_sha256': sha((output/archive_name).read_bytes()),
        'archive_bytes': (output/archive_name).stat().st_size,
        'prefix': prefix, 'tracked_files_verified': len(files),
        'manifest': manifest_name, 'manifest_sha256': sha(manifest),
        'manifest_entries_verified': len(checksums),
        'archive_all_bytes_and_modes_match_git': True,
        'all_tracked_files_utf8': True,
        'git_metadata_in_archive': False,
        'scope': 'Source/evidence only; no binary release, upstream acceptance, access change or external contact',
        'final_history_report': 'history-final.json (separate targeted reachable-history scan)',
    }
    (output/'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8', newline='\n')
    (output/'SHA256SUMS').write_text(''.join(sha((output/name).read_bytes())+'  '+name+'\n' for name in [archive_name, 'receipt.json']), encoding='utf-8', newline='\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
