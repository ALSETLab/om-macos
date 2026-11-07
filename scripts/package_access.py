"""Check/normalize access metadata on a copied macOS developer-preview bundle."""
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess


def audit(app):
    app = Path(app).resolve()
    issues = []; modes = {}; acl_entries = 0
    if not app.is_dir():
        raise ValueError('Missing app directory')
    paths = [app, *sorted(app.rglob('*'))]
    regular = []
    for path in paths:
        name = str(path.relative_to(app))
        if path.is_symlink():
            if not path.resolve().is_relative_to(app) or not path.exists():
                issues.append({'path': name, 'error': 'Broken/external bundle symlink'})
            continue
        mode = stat.S_IMODE(path.stat().st_mode)
        directory = path.is_dir()
        if not directory and not path.is_file():
            issues.append({'path': name, 'error': 'Unexpected nonregular entry'})
            continue
        modes[name] = {'mode': oct(mode), 'kind': 'directory' if directory else 'file'}
        needed = 0o555 if directory or mode & 0o111 else 0o444
        if mode & needed != needed or mode & 0o7022:
            issues.append({'path': name, 'mode': oct(mode),
                           'error': 'Non-owner access missing or unsafe write/special bits'})
        regular.append(path)
    # Audit ACLs separately: mode bits alone cannot prove another UID has access.
    for start in range(0, len(regular), 150):
        text = subprocess.check_output(['/bin/ls', '-lde', *map(str, regular[start:start+150])], text=True)
        entries = [line for line in text.splitlines() if re.match(r'^\s*\d+:\s', line)]
        acl_entries += len(entries)
    if acl_entries:
        issues.append({'error': 'ACL entries require explicit review', 'count': acl_entries})
    digest = hashlib.sha256(json.dumps(modes, sort_keys=True).encode()).hexdigest()
    return {'status': 'PASS' if not issues else 'FAIL', 'entries_checked': len(paths),
            'mode_manifest_sha256': digest, 'acl_entries': acl_entries, 'issues': issues,
            'scope': 'Static non-owner read/traverse/execute and ACL audit; not an actual user login/runtime test'}


def require_access(app):
    report = audit(app)
    if report['status'] != 'PASS':
        raise ValueError('App is not safely readable/executable by another local account: '+
                         json.dumps(report['issues'][:5]))
    return report


def normalize(app):
    """Call only on a fresh copy; retain bytes/xattrs/quarantine and executable roles."""
    app = Path(app)
    changes = []
    for path in [app, *app.rglob('*')]:
        if path.is_symlink():
            continue
        old = stat.S_IMODE(path.stat().st_mode)
        if old & 0o7000:
            raise ValueError('Unexpected special mode bits: '+str(path))
        new = 0o755 if path.is_dir() or old & 0o111 else 0o644
        if old != new:
            path.chmod(new)
            changes.append({'path':str(path.relative_to(app)), 'before':oct(old), 'after':oct(new)})
    return changes
