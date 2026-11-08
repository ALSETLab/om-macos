#!/usr/bin/env python3
"""Copy a preview, integrate verified notices and re-sign the copy ad-hoc.

No runtime/model repair, Developer ID signing, upload or legal-clearance claim.
"""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
from package_access import normalize, require_access


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['app', 'review', 'root']:
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    app, review, root = args.app.resolve(), args.review.resolve(), args.root.resolve()
    project = Path(__file__).resolve().parents[1]
    if root.exists() or any(root.is_relative_to(p) for p in [project, app, review]):
        parser.error('Use a fresh output root outside repository/app')
    inventory = json.loads((review/'summary.json').read_text())
    if not inventory.get('notices'):
        raise ValueError('No reviewed notice records')
    for record in inventory['notices']:
        p = (review/'Notices'/record['notice']).resolve()
        if not p.is_relative_to(review/'Notices') or sha(p) != record['sha256']:
            raise ValueError('Missing or changed notice: '+record['notice'])
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', app], check=True)
    root.mkdir(parents=True)
    candidate = root/app.name
    subprocess.run(['/usr/bin/ditto', str(app), str(candidate)], check=True)
    destination = candidate/'Contents/Resources/Notices/Collected'
    shutil.copytree(review/'Notices', destination)
    index = [{'file': x['notice'], 'sha256': x['sha256']} for x in inventory['notices']]
    (destination/'INDEX.json').write_text(json.dumps(index, indent=2)+'\n')
    (destination/'README.txt').write_text('''Conservative source notice and attribution collection

Original upstream text and notices are preserved. This collection includes
source/platform/build/test notices; inclusion does not mean every listed
component is linked into this macOS app. No blanket BSD license is applied.

Recovered source inputs, local patches and build recipes are retained in a
separate local source kit. Notice integration alone is not complete source
delivery or distribution clearance. Pair the reviewed source materials with
any eventual binary distribution and retain the applicable upstream terms.

This remains an ad-hoc local developer preview. Developer ID/notarization,
component/source-coverage review and fresh-account/second-host acceptance are
recorded separately in ALSETLab/om-macos. No official release is implied.
''')
    permission_changes = normalize(candidate)
    subprocess.run(['/usr/bin/codesign', '--force', '--sign', '-', candidate], check=True)
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', candidate], check=True)
    # Signing the enclosing app changes its entry executable's signature and
    # CodeResources, but must not change its machine code or other old payload.
    info = plistlib.loads((app/'Contents/Info.plist').read_bytes())
    entry = Path('Contents/MacOS')/info['CFBundleExecutable']
    permitted = {str(entry), 'Contents/_CodeSignature/CodeResources'}
    changed = []
    for source in sorted(app.rglob('*')):
        rel = source.relative_to(app)
        if source.is_symlink():
            if (candidate/rel).readlink() != source.readlink():
                raise ValueError('Changed symlink '+str(rel))
        elif source.is_file() and sha(source) != sha(candidate/rel):
            changed.append(str(rel))
    if set(changed)-permitted:
        raise ValueError('Unexpected existing payload changes: '+str(changed))
    def code(path):
        return '\n'.join(subprocess.check_output(['/usr/bin/otool', '-s', '__TEXT', '__text', path], text=True).splitlines()[1:])
    if code(app/entry) != code(candidate/entry):
        raise ValueError('Entry executable machine code changed')
    report = {'status': 'STAGED; RELEASE_REVIEW_PENDING', 'app': str(candidate),
              'scope': __doc__, 'notice_count': len(index), 'changed_existing_files': changed,
              'permission_changes': permission_changes, 'package_access': require_access(candidate),
              'entry_text_unchanged': True, 'other_existing_payload_unchanged': True,
              'signature': 'ad-hoc; deep strict verification passes',
              'source_app': str(app), 'source_notices': str(review),
              'remaining': inventory['remaining']}
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
