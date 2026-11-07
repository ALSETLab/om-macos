"""Integrity helpers for local source archives; no code execution or license verdict."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
from package_access import require_access


def stream_sha(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024*1024), b''):
        digest.update(block)
    return digest.hexdigest()


def sha(path):
    with Path(path).open('rb') as stream:
        return stream_sha(stream)


def safe_name(name):
    path = PurePosixPath(name)
    if not name or path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('Unsafe archive/manifest path: '+name)
    return str(path)


def payload(app):
    records = {}
    for path in sorted(Path(app).rglob('*')):
        relative = str(path.relative_to(app))
        if path.is_symlink():
            records[relative] = {'symlink': str(path.readlink())}
        elif path.is_file():
            records[relative] = {'sha256': sha(path), 'bytes': path.stat().st_size}
    return records


def verify(archive, app=None):
    with tarfile.open(archive) as tar:
        members = {}
        for member in tar:
            safe_name(member.name)
            if member.isdir():
                continue
            if not member.isfile() or member.name in members:
                raise ValueError('Nonregular or duplicate archive entry: '+member.name)
            members[member.name] = member
        manifests = [n for n in members if n.count('/') == 1 and n.endswith('/SHA256SUMS')]
        if len(manifests) != 1:
            raise ValueError('Expected exactly one top-level checksum manifest')
        checksum_name = manifests[0]
        prefix = checksum_name.rsplit('/', 1)[0]+'/'
        records = {}
        for row in tar.extractfile(members[checksum_name]).read().decode().splitlines():
            digest, relative = row.split('  ', 1)
            relative = safe_name(relative)
            if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest) or relative in records:
                raise ValueError('Invalid/duplicate checksum record')
            records[relative] = digest
        if set(members) != {prefix+p for p in records} | {checksum_name}:
            raise ValueError('Archive file set differs from checksum manifest')
        for name, digest in records.items():
            stream = tar.extractfile(members[prefix+name])
            if stream_sha(stream) != digest:
                raise ValueError('Checksum mismatch: '+name)
        candidate = json.loads(tar.extractfile(members[prefix+'Candidate/CANDIDATE.json']).read())
        access = None
        if app is not None:
            if payload(app) != candidate['app_payload']:
                raise ValueError('Source kit does not match supplied app payload')
            access = require_access(app)
            expected = candidate.get('app_access', {}).get('mode_manifest_sha256')
            if expected and access['mode_manifest_sha256'] != expected:
                raise ValueError('App permission metadata differs from source-kit binding')
    return {'status': 'PASS', 'files_verified': len(records), 'archive_sha256': sha(archive),
            'app_payload_match': app is not None, 'app_access': access,
            'scope': 'Archive integrity, declared app binding and static access audit; not a login/runtime or license clearance'}
