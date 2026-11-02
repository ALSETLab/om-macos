"""Record profile04 evidence after staged build and independent checks pass."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

project = Path(__file__).resolve().parent.parent
root = Path.home() / 'Developer/om-macos-build'
profile = 'gui-v1.27.2-apple-04'
logs = root / ('logs/' + profile)
install = root / ('install-' + profile)
source = root / 'source-gui-v1.27.2'
results = project / 'results'
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):
    return json.loads(Path(path).read_text())
def git(*args):
    return subprocess.check_output(['git', '-C', str(source), *args], text=True).strip()
old = read(results / 'GUI-BUILD-MANIFEST-03.json')
m = json.loads(json.dumps(old).replace('gui-v1.27.2-apple-03', profile))
m['status'] = 'BUILD_AND_NONINTERACTIVE_CHECKS_PASS; GUI_VALIDATION_IN_PROGRESS'
m['stage_exit_codes'] = {s: int((logs / ('stage-' + s + '.exit')).read_text()) for s in ['prepare-rhi', 'configure', 'build', 'install', 'smoke', 'msl']}
assert all(v == 0 for v in m['stage_exit_codes'].values())
m['source']['status'] = git('status', '--porcelain=v1').splitlines()
m['patches']['patches/v1.27.2-omedit-macos-rhi.patch'] = sha(project / 'patches/v1.27.2-omedit-macos-rhi.patch')
m['source_diff_sha256'] = sha(logs / 'source-patches-before-configure.patch')
m['runner_sha256'] = sha(project / 'scripts/run-gui-trial.sh')
m['executed_runner_sha256'] = sha(logs / 'run-gui-trial.executed.sh')
assert m['runner_sha256'] == m['executed_runner_sha256']
m['cmake_cache_sha256'] = sha(root / ('build-' + profile) / 'CMakeCache.txt')
m['binary_sha256'] = {path: sha(path) for path in m['binary_sha256']}
log = (logs / 'build.log').read_text()
m['build_wall_seconds'] = float(re.search(r'([\d.]+)\s+real\s+[\d.]+\s+user', log).group(1))
m['build_steps'] = max(int(n) for n in re.findall(r'\[(\d+)/\d+\]', log))
for key, name in [('decay', 'decay-numerical.json'), ('msl', 'msl-numerical.json')]:
    m[key] = read(logs / name)
    assert m[key]['status'] == 'PASS'
    shutil.copy2(logs / name, results / ('GUI-' + key.upper() + '.json'))
for src, dest in [('smoke.log', 'GUI-DECAY.log'), ('msl.log', 'GUI-MSL.log')]:
    shutil.copy2(logs / src, results / dest)
a = read(results / 'GUI-MACHO-AUDIT.json')
assert a['status'] == 'PASS'
m['macho_audit'].update(status=a['status'], roots=len(a['roots']), unique_non_system_images=len(a['images']), context_specific_dependency_edges=len(a['dependency_edges']), problems=a['problems'])
for key, f in [('ffi_probe', 'GUI-FFI-PROBE.json'), ('bundle_metadata', 'GUI-BUNDLE-METADATA.json')]:
    m[key] = read(results / f)
    assert m[key]['status'] == 'PASS'
m['interactive_validation'] = {
    'status': 'IN_PROGRESS', 'authorization_missing': False,
    'access': 'Computer-use retry now succeeds',
    'prior_profile03': {'launch': 'PASS', 'open_edit_save': 'PASS', 'gui_simulation': 'PASS', 'numerical_check': read(results / 'GUI-INTERACTIVE-DECAY.json'), 'plot_and_export': 'PASS', 'documentation': 'FAIL: black with Qt RHI/OpenGL mismatch'},
    'pending': ['Profile04 library startup/browsing', 'Profile04 visual Documentation', 'Profile04 GUI simulation/plot/relaunch'],
    'report': 'results/GUI-INTERACTIVE.txt',
}
m['installed_gui_libraries'] = read(results / 'GUI-INSTALLED-LIBRARIES.json')
m['cli_baseline']['omc_sha256_unchanged'] = sha(root / 'install-cli-v1.27.2-apple-03/bin/omc') == read(results / 'CLI-BUILD-MANIFEST.json')['omc_sha256']
assert m['cli_baseline']['omc_sha256_unchanged']
m['prior_attempts'] = old['prior_attempts'] | {'gui-v1.27.2-apple-03': 'Build, compiler checks, actual launch/edit/simulation/plot passed. Documentation black due to mixed Qt graphics backends; fixed for testing in profile04.'}
m['limitations'][0] = 'Profile04 interactive validation is in progress; Terminal UI automation is unsupported by the computer-use tool'
(results / 'GUI-BUILD-MANIFEST.json').write_text(json.dumps(m, indent=2) + '\n')
print('Recorded profile04 build and independent checks; interactive checks remain.')
