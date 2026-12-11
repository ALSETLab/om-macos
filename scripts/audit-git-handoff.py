#!/usr/bin/env python3
"""Targeted, redacted scan of reachable Git content; never prints matched values.

Read-only. Includes all locally fetched refs, not server-internal/unreachable
objects, LFS payloads or hosting-service attachments. Findings need review.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

PATTERNS = {
    'github-token': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b'),
    'aws-access-key': re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    'private-key': re.compile(r'-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----'),
    'slack-token': re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{20,}\b'),
    'google-api-key': re.compile(r'\bAIza[A-Za-z0-9_-]{35}\b'),
    'jwt-shaped-value': re.compile(r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b'),
    'credential-assignment': re.compile(r'''(?i)\b(?:password|passwd|api[_-]?key|client[_-]?secret|access[_-]?token|auth[_-]?token)\b["']?\s*[:=]\s*["']([^\s"']{8,})["']'''),
    'http-credentials': re.compile(r'https?://[^\s/@:]+:[^\s/@]+@'),
    'authorization-value': re.compile(r'(?i)\bAuthorization\s*[:=]\s*["\']?(?:Bearer|Basic)\s+[A-Za-z0-9+/_=-]{12,}'),
    'personal-macos-path': re.compile(r'/' + r'Users/(?!(?:USER|Shared|runner)(?:/|\b)|\*)([^/\s"\\]+)'),
    'personal-windows-path': re.compile(r'''[A-Za-z]:[/\\]+Users[/\\]+(?!(?:USER|Public|runneradmin)(?:[/\\]|["']|$))[^/\\\s"']+'''),
    'lfs-pointer': re.compile(r'^version https://git-lfs.github.com/spec/v1$', re.M),
}
SENSITIVE_PATH = re.compile(r'(?:^|/)(?:\.env(?:\.[^/]*)?|id_(?:rsa|ed25519)|credentials|\.DS_Store|[^/]+\.(?:keychain(?:-db)?|p12|pfx|pem|dmg|app|png|jpe?g|mov|mp4|zip|tar|gz|bundle))$', re.I)
EMAIL = re.compile(r'\b[A-Za-z0-9.!#$%&\x27*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.')
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    def git(*parts):
        return subprocess.check_output(['git', '-C', str(root), *parts])
    if git('rev-parse', '--is-shallow-repository').strip() != b'false':
        raise SystemExit('Refusing to describe a shallow clone as a history scan')
    refs = git('for-each-ref', '--format=%(objectname) %(refname)').decode().splitlines()
    listing = git('rev-list', '--objects', '--all').decode().splitlines()
    objects = [(line.split(' ', 1) + [''])[:2] for line in listing]
    findings, counts, emails, authors = [], Counter(), set(), set()
    head_objects = {line.split()[2].decode() for line in git('ls-tree', '-r', 'HEAD').splitlines()}
    def scan(oid, kind, path, data):
        counts[kind + '_bytes'] += len(data)
        if kind == 'tree':
            return
        try:
            content = data.decode('utf-8')
        except UnicodeDecodeError:
            findings.append({'object': oid, 'kind': kind, 'path': path,
                             'category': 'non-utf8-object', 'in_head_tree': oid in head_objects,
                             'sha256': digest(data), 'bytes': len(data)})
            return
        if kind in ('commit', 'tag'):
            for line in content.splitlines():
                if line.startswith(('author ', 'committer ', 'tagger ')):
                    authors.update(digest(x.lower().encode()) for x in EMAIL.findall(line))
        emails.update(digest(x.lower().encode()) for x in EMAIL.findall(content))
        for category, pattern in PATTERNS.items():
            for match in pattern.finditer(content):
                findings.append({'object': oid, 'kind': kind, 'path': path,
                                 'category': category, 'in_head_tree': oid in head_objects,
                                 'line': content.count('\n', 0, match.start()) + 1,
                                 'match_sha256': digest(match.group().encode())})
    proc = subprocess.Popen(['git', '-C', str(root), 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for oid, path in objects:
        proc.stdin.write((oid + '\n').encode()); proc.stdin.flush()
        header = proc.stdout.readline().decode().split()
        if len(header) != 3 or header[0] != oid:
            raise RuntimeError('Unexpected Git object header')
        kind, size = header[1], int(header[2])
        data = proc.stdout.read(size)
        if len(data) != size or proc.stdout.read(1) != b'\n':
            raise RuntimeError('Incomplete Git object')
        counts[kind] += 1
        scan(oid, kind, path, data)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError('git cat-file failed')
    # --name-only inspects historical names as well as the one path Git assigns
    # to each distinct blob in rev-list. Deleted/renamed paths remain visible.
    paths = sorted(set(x for x in git('log', '--all', '--format=', '--name-only').decode().splitlines() if x))
    for path in paths:
        if SENSITIVE_PATH.search(path):
            findings.append({'category': 'sensitive-or-packaged-path', 'path': path})
        for category in ('personal-macos-path', 'personal-windows-path'):
            if PATTERNS[category].search(path):
                findings.append({'category': 'personal-path-in-filename', 'path_sha256': digest(path.encode())})
    report = {
        'status': 'REVIEW_REQUIRED' if findings else 'NO_PATTERN_FINDINGS',
        'scope': 'All objects reachable from locally fetched refs; targeted patterns, UTF-8 and historical filenames. Not a guarantee of absence of secrets.',
        'exclusions': ['unreachable/reflog-only/server-internal objects', 'remote refs not fetched', 'LFS payloads', 'GitHub issues/comments/attachments', 'external logs/builds/apps/screenshots'],
        'head': git('rev-parse', 'HEAD').decode().strip(),
        'head_tree': git('rev-parse', 'HEAD^{tree}').decode().strip(),
        'scanner_sha256': digest(Path(__file__).read_bytes()),
        'refs': refs, 'object_counts': dict(sorted(counts.items())),
        'historical_paths': len(paths), 'email_identity_hashes': sorted(emails),
        'git_metadata_email_identity_hashes': sorted(authors),
        'finding_counts': dict(sorted(Counter(x['category'] for x in findings).items())),
        'findings': findings,
    }
    out = Path(args.output)
    out.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: report[k] for k in ('status', 'head', 'object_counts', 'historical_paths', 'finding_counts')}, indent=2))


if __name__ == '__main__':
    main()
