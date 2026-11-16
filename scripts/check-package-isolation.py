#!/usr/bin/env python3
"""Exercise packaged native routes with a fresh HOME and denied old dependencies.

Uses the existing model/FMI recipes and numerical checks. This process sandbox
test is neither a new macOS account nor a pristine OS/second-machine test.
"""
import argparse
import json
from pathlib import Path
import subprocess
from modelica_profiles import render_fixture


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app', type=Path, required=True)
    parser.add_argument('--old-base', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--developer-dir', type=Path, default=Path('/Applications/Xcode.app/Contents/Developer'),
                        help='Explicit developer toolchain profile; default retains validated full Xcode')
    parser.add_argument('--deny-prefix', type=Path, action='append', default=[],
                        help='Additional previous dependency root to deny (repeatable)')
    args = parser.parse_args()
    if not args.developer_dir.is_dir():
        parser.error('--developer-dir must identify an installed developer directory')
    app, root, old = args.app.resolve(), args.root.resolve(), args.old_base.resolve()
    project = Path(__file__).resolve().parents[1]
    if (root.exists() or root.is_relative_to(project) or root.is_relative_to(old)
            or root.is_relative_to(app) or app.is_relative_to(old)):
        parser.error('Use a new root outside the repo/old base and a relocated app')
    root.mkdir(parents=True)
    for name in ['home', 'tmp', 'work', 'logs']:
        (root/name).mkdir()
    prefix = app/'Contents/Resources/omc'
    libraries = app/'Contents/Resources/libraries'
    blocked = [Path('/opt/homebrew'), old, Path.home()/'.openmodelica',
               Path.home()/'.config/openmodelica',
               Path.home()/'Library/Application Support/ALSETLab/OpenModelica-1.27.2-preview']
    for value in args.deny_prefix:
        path = value.expanduser().resolve()
        if root.is_relative_to(path) or app.is_relative_to(path) or project.is_relative_to(path):
            parser.error('Additional denial must not contain the candidate, outputs or recipe')
        blocked.append(path)
    # Use a real readable file even when Homebrew has never been installed.
    canary = root/'denial-control.txt'
    canary.write_text('OpenModelica isolation control\n')
    blocked.append(canary)
    policy = root/'isolation.sb'
    policy.write_text('(version 1)\n(allow default)\n(deny file-read* file-write* '+
                      ' '.join('(subpath '+json.dumps(str(p))+')' for p in blocked)+')\n')
    sandbox = ['/usr/bin/sandbox-exec', '-f', str(policy)]
    env = {'HOME': str(root/'home'), 'TMPDIR': str(root/'tmp')+'/',
           'PATH': str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',
           'OM_VALIDATION_PATH': str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',
           'DEVELOPER_DIR': str(args.developer_dir.resolve()),
           'OPENMODELICAHOME': str(prefix), 'OPENMODELICALIBRARY': str(libraries),
           'CMAKE_GENERATOR': 'Ninja', 'PYTHONDONTWRITEBYTECODE': '1', 'LANG': 'en_US.UTF-8',
           'XDG_CONFIG_HOME': str(root/'home/.config')}
    report = {'status': 'RUNNING', 'scope': __doc__, 'blocked_paths': list(map(str, blocked)),
              'environment': env, 'stages': [], 'clean_machine_claim': False,
              'not_exercised': ['new macOS account/login session', 'clean OS/second host',
                                'GUI in sandbox', 'independent FMPy host', 'CS-only/coupled cases']}

    def run(name, command, cwd=None, summary=None, timeout=900):
        command = list(map(str, command))
        with (root/'logs'/(name+'.log')).open('w') as log:
            result = subprocess.run(sandbox+command, cwd=cwd or root/'work', env=env,
                                    stdout=log, stderr=subprocess.STDOUT, timeout=timeout)
        entry = {'name': name, 'command': command, 'exit': result.returncode}
        report['stages'].append(entry)
        if result.returncode:
            raise RuntimeError(name+' failed; preserved log: '+str(root/'logs'/(name+'.log')))
        if summary:
            entry['result'] = json.loads(summary.read_text())['status']
            if entry['result'] != 'PASS':
                raise ValueError(name+' did not pass its existing numerical criteria')
        print(name+': PASS', flush=True)

    python = ['/usr/bin/python3', '-B']  # Apple's test driver; not a package prerequisite.
    scripts = project/'scripts'
    try:
        # A real readable input must become inaccessible under exactly this policy.
        control = subprocess.run(sandbox+['/bin/cat', str(canary)], env=env,
                                 capture_output=True, text=True)
        report['denial_control'] = {'kind': 'fresh-result-file', 'path': str(canary),
                                    'exit': control.returncode, 'stderr': control.stderr}
        if (control.returncode == 0 or 'Operation not permitted' not in control.stderr
                or str(canary) not in control.stderr):
            raise ValueError('Sandbox did not demonstrate intended denial')
        run('version', [app/'Contents/MacOS/omc', '--version'])
        run('models', [*python, scripts/'check-openipsl.py', '--root', root/'models',
                       '--install', prefix, '--libraries', libraries, '--openipsl-version', '3.1.0'],
            summary=root/'models/summary.json')
        export = root/'me-export'; export.mkdir()
        for name in ['OpenIPSL_SMIB_FMU.mo', 'fmi-export.mos']:
            render_fixture(project/'models'/name, export/name, '3.1.0')
        run('me-export', [prefix/'bin/omc', 'fmi-export.mos'], cwd=export)
        reference = export/'native.csv'
        run('native-reference', [export/'SMIB_native', '-r='+str(reference), '-lv=LOG_STATS'], cwd=export)
        run('me-import-oms', [*python, scripts/'check-fmi-repairs.py', '--install', prefix,
                             '--fmu', export/'OpenIPSL_SMIB_FMU.fmu', '--native', reference,
                             '--output-directory', root/'me-import'], summary=root/'me-import/summary.json')
        run('cs-build', [*python, scripts/'build-cs-controls.py', '--root', root/'cs-controls',
                         '--install', prefix, '--libraries', libraries,
                         '--modelica-fmi', libraries/'FMI', '--openipsl-version', '3.1.0'],
            summary=root/'cs-controls/summary.json')
        run('cs-repeat', [*python, scripts/'check-cs-repairs.py', '--root', root/'cs-controls',
                          '--reference', reference, '--output', root/'cs-repeat'],
            summary=root/'cs-repeat/summary.json')
        run('signature', ['/usr/bin/codesign', '--verify', '--deep', '--strict', app])
        report['status'] = 'PASS'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
        print(report['status']+': '+str(root/'summary.json'), flush=True)


if __name__ == '__main__':
    main()
