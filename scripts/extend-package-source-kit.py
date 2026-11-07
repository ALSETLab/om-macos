#!/usr/bin/env python3
"""Extend a verified transferred source kit for the local Cocoa-repaired preview.

Preserve all nonmetadata baseline source bytes. Record/omit AppleDouble metadata,
add exact Cocoa/build inputs and bind the new archive to the candidate payload.
No dependency installation, source execution, source rebuild or legal clearance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
from source_kit import payload, safe_name, sha, verify
from package_access import require_access
import re


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['archive', 'app', 'qt-root', 'extra-sources', 'root']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--archive-sha256', required=True)
    parser.add_argument('--artifact-name', default='OpenModelica-1.27.2-Mini-r1-SourceKit')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', args.artifact_name):
        parser.error('Use a single safe artifact basename')
    app_access = require_access(args.app)
    project = Path(__file__).resolve().parents[1]
    root = args.root.resolve()
    protected = [project, args.app.resolve(), args.qt_root.resolve(), args.extra_sources.resolve()]
    if root.exists() or any(root.is_relative_to(p) for p in protected):
        parser.error('Use a fresh output directory outside all input trees/repository')
    if sha(args.archive) != args.archive_sha256:
        raise ValueError('Baseline archive SHA256 mismatch')
    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(args.app)], check=True)
    root.mkdir(parents=True)
    kit = root/'source-kit'; kit.mkdir()
    metadata = []; copied = 0
    # Index the small manifest first, then stream the compressed archive once.
    # Random extraction in manifest order repeatedly rewinds a large gzip file.
    with tarfile.open(args.archive) as tar:
        summaries = [m for m in tar.getmembers() if m.name.count('/') == 1 and m.name.endswith('/summary.json')]
        if len(summaries) != 1:
            raise ValueError('Ambiguous baseline summary')
        summary = json.loads(tar.extractfile(summaries[0]).read())
        prefix = summaries[0].name.rsplit('/', 1)[0]+'/'
    expected = {}
    for record in summary['files']:
        name = safe_name(record['file'])
        if name in expected:
            raise ValueError('Duplicate baseline manifest record')
        expected[name] = record
    seen = set()
    with tarfile.open(args.archive, 'r|gz') as tar:
        for member in tar:
            if not member.name.startswith(prefix):
                continue
            name = member.name[len(prefix):]
            if name not in expected:
                continue  # Native tar's extra metadata entries are not source records.
            if name in seen or not member.isfile():
                raise ValueError('Duplicate/nonregular source entry: '+name)
            seen.add(name)
            record = expected[name]
            data = tar.extractfile(member).read()
            digest = hashlib.sha256(data).hexdigest()
            if Path(name).name.startswith('._') and data.startswith(bytes.fromhex('00051607')):
                metadata.append({'path': name, 'manifest_sha256': record['sha256'],
                                 'archive_sha256': digest, 'bytes': len(data),
                                 'disposition': 'Omitted AppleDouble metadata; raw archive bytes preserved separately'})
                target = kit/'Evidence'/(str(len(metadata))+'-AppleDouble.bin')
            else:
                if digest != record['sha256'] or len(data) != record['bytes']:
                    raise ValueError('Changed baseline source: '+name)
                target = kit/name
                copied += 1
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            target.chmod(member.mode & 0o777)
    if seen != set(expected):
        raise ValueError('Missing baseline source entries')
    save(kit/'Evidence/baseline-summary.json', summary)
    save(kit/'Evidence/baseline-verification.json', {'archive_sha256': args.archive_sha256,
         'matching_nonmetadata_entries': copied, 'metadata_exceptions': metadata,
         'originals_unchanged': True})
    candidate = kit/'Candidate'; candidate.mkdir()
    recipe = candidate/'recipe'
    recipe.mkdir()
    for name in ['scripts', 'native', 'patches', 'locks', 'plans', 'research', 'docs', 'models', 'tests', 'LICENSES']:
        shutil.copytree(project/name, recipe/name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for name in ['LICENSE', 'LICENSE-SCOPE.md', 'REBUILD.md', 'THIRD_PARTY_NOTICES.md', 'AGENTS.md']:
        shutil.copyfile(project/name, recipe/name)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=project, text=True).strip()
    subprocess.run(['git', 'archive', '--format=tar.gz', '--output='+str(recipe/'committed-recipe.tar.gz'), commit], cwd=project, check=True)
    (recipe/'working-changes.patch').write_bytes(subprocess.check_output(['git', 'diff', '--binary', 'HEAD'], cwd=project))
    shutil.copytree(args.app/'Contents/Resources/Notices/Mini-r1', candidate/'app-notices')
    qt = candidate/'qt'; qt.mkdir()
    for name in ['qt-6.12.0-accessibility-lifetime.patch', 'qt-6.12.0-accessibility-destroy-event.patch']:
        shutil.copyfile(project/'patches'/name, qt/name)
    shutil.copyfile(args.qt_root/'source/CMakeLists.txt', qt/'CMakeLists.txt')
    for name in ['control-configure.log', 'control-build.log', 'repaired-configure.log', 'repaired-build.log', 'candidate-source.json', 'patch-check.json']:
        shutil.copyfile(args.qt_root/'results'/name, qt/name)
    cache = (args.qt_root/'build/repaired/CMakeCache.txt').read_text()
    (qt/'CMakeCache.txt').write_text(cache)
    recovery = json.loads((args.extra_sources/'summary.json').read_text())
    if recovery['status'] != 'PASS':
        raise ValueError('Extra build-source recovery incomplete')
    dependencies = []
    for item in recovery['inputs']:
        source = Path(item['file'])
        if sha(source) != item['sha256']:
            raise ValueError('Changed extra build source')
        target = qt/'build-sources'/item['formula']/source.name
        target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(source, target)
        dependencies.append({k:item[k] for k in ['formula', 'url', 'sha256', 'bytes']})
    for formula in ['molten-vk', 'vulkan-headers']:
        cellar = (Path('/opt/homebrew/opt')/formula).resolve()
        target = qt/'build-dependencies'/formula; target.mkdir(parents=True)
        for name in ['.brew', 'include']:
            shutil.copytree(cellar/name, target/name, symlinks=True)
        for name in ['INSTALL_RECEIPT.json', 'sbom.spdx.json']:
            shutil.copyfile(cellar/name, target/name)
        for path in cellar.iterdir():
            if path.is_file() and path.name.upper().startswith(('LICENSE', 'COPYING', 'NOTICE')):
                shutil.copyfile(path, target/path.name)
    save(qt/'build-source-inputs.json', dependencies)
    app_data = payload(args.app)
    report = {'status': 'ASSEMBLED_AND_BOUND; DISTRIBUTION_REVIEW_OPEN',
              'baseline_archive_sha256': args.archive_sha256, 'baseline_source_entries': copied,
              'AppleDouble_exceptions': metadata, 'recipe_commit': commit,
              'recipe_working_tree_snapshot': True,
              'qt_source': 'sources/homebrew/qtbase/a951bd163c7b-qtbase-everywhere-src-6.12.0.tar.xz',
              'qt_private_ABI': 'Homebrew qtbase 6.12.0_2; ARM64; CLT/SDK 27.2',
              'qt_build_sources': dependencies, 'app_payload': app_data, 'app_access': app_access,
              'precompiled_source_fixtures': 'Historical upstream OMSimulator test fixtures retained as evidence; never used as compiler rebuild inputs',
              'scope': __doc__, 'remaining': ['Compiled static/Chromium component coverage and applicable terms review',
               'Full Qt-library replacement/relink and hardened-signing validation', 'Fresh Standard-account login/test', 'Developer ID and notarization']}
    save(candidate/'CANDIDATE.json', report)
    (kit/'README.txt').write_text('''Matching source inputs for the local Mini Cocoa-repaired preview

Candidate/CANDIDATE.json binds this kit to every file/symlink of the app.
Candidate/recipe contains the current recipes, patches, tests and license scope.
Candidate/qt contains both Cocoa patches, actual adapter/build records and the
recorded header-source archives/installed headers used by this local build.
The original 29 Homebrew source archives and four patches, nine pinned Git
snapshots, repaired FMI sources, locked crates and notices remain under sources
and Notices. Historical source-kit paths are evidence, not portable inputs.
Regenerate FMUs/wrappers and use fresh unsynced roots as the recipe instructs.

Evidence records the sole historical AppleDouble metadata exception. Its raw
archive bytes are retained as .bin; it is omitted from the source file set.
All nonmetadata baseline source bytes were verified and retained unchanged.
This archive is written without macOS-generated AppleDouble entries.

Verify with Candidate/recipe/scripts/verify-package-source-kit.py, passing the
archive and optionally --app. SHA256SUMS covers every regular file except itself.
This is technical source/integrity preparation, not distribution clearance.
Read Candidate/recipe/docs/PACKAGE-LICENSE-REVIEW.md for open review items.
''')
    # Dereference only verified build-header links within their installed prefix.
    for path in kit.rglob('*'):
        if path.is_symlink():
            resolved = path.resolve()
            if not resolved.is_file() or not str(resolved).startswith('/opt/homebrew/'):
                raise ValueError('Unexpected build-header symlink: '+str(path))
            data = resolved.read_bytes(); path.unlink(); path.write_bytes(data)
    files = [p for p in sorted(kit.rglob('*')) if p.is_file()]
    (kit/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(kit))+'\n' for p in files))
    archive = root/(args.artifact_name+'.tar.gz')
    with tarfile.open(archive, 'w:gz', format=tarfile.PAX_FORMAT) as tar:
        tar.add(kit, arcname='source-kit', recursive=True)
    result = verify(archive, args.app)
    result.update(baseline_source_entries=copied, metadata_exceptions=metadata,
                  app_payload_entries=len(app_data), status='PASS_INTEGRITY_AND_APP_BINDING; DISTRIBUTION_REVIEW_OPEN')
    save(root/'summary.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
