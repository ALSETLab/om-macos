#!/usr/bin/env python3
"""Validate two coupled CS-only FMUs in a fresh, unsynced local directory."""
import argparse
import csv
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
STEPS = [.1, .05, .025, .0125]
SIGNALS = ['x', 'z', 'y']
STOP = 5.
MODELICA_STOP = STOP + STEPS[-1]/2
HOST_LIMIT = 2e-7


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact(t, d):
    # exp(M*t) = exp(tau*t)*(I*cosh(q*t)+(M-tau*I)*sinh(q*t)/q)
    # M=[[-1,1],[1,-2+d]], initial vector [1,.5].
    tau = (-3+d)/2
    q = math.sqrt(((-1-(-2+d))/2)**2 + 1)
    c, s = math.cosh(q*t), math.sinh(q*t)/q
    x = math.exp(tau*t)*(c+s*((-1-tau)+.5))
    z = math.exp(tau*t)*(.5*c+s*(1+.5*(-2+d-tau)))
    return dict(time=t, x=x, z=z, y=x+d*z)


def recurrence(h, d):
    x, z, y = 1., .5, 1.+.5*d
    result = [dict(time=0., x=x, z=z, y=y)]
    ea, eb = math.exp(-h), math.exp(-2*h)
    for n in range(1, round(STOP/h)+1):
        old_z, old_y = z, y
        x = ea*x + (1-ea)*old_z
        z = eb*z + (1-eb)*old_y/2
        y = x + d*old_z  # held input from the preceding communication point
        result.append(dict(time=n*h, x=x, z=z, y=y))
    return result


def read_grid(path, h):
    with path.open() as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    if not rows or not all(math.isfinite(r[k]) for r in rows for k in ['time']+SIGNALS):
        raise ValueError(f'Empty/nonfinite result: {path}')
    if any(b['time'] < a['time']-1e-12 for a, b in zip(rows, rows[1:])):
        raise ValueError('Time runs backwards')
    grid = {round(r['time']/h): r for r in rows
            if abs(r['time']-round(r['time']/h)*h) < 1e-8}
    if set(grid) != set(range(round(STOP/h)+1)):
        raise ValueError(f'Incomplete regular grid: {path}; {len(grid)} points')
    return [grid[n] for n in range(len(grid))]


def errors(actual, reference):
    if len(actual) != len(reference):
        raise ValueError('Grid sizes differ')
    if any(abs(a['time']-b['time']) > 1e-8 for a, b in zip(actual, reference)):
        raise ValueError('Grid times differ')
    return {k: max(abs(a[k]-b[k]) for a, b in zip(actual, reference)) for k in SIGNALS}


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['time']+SIGNALS)
        writer.writeheader()
        writer.writerows(rows)


def fmpy_worker(root, h, d, output, reverse=False):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    from fmpy.validation import validate_fmu
    instances = []
    with tempfile.TemporaryDirectory(prefix='coupled-cs-') as directory:
        try:
            for name, initial_input in [('StageA', .5), ('StageB', 1+.5*d)]:
                path = root/(name+'_ARM64.fmu')
                issues = validate_fmu(str(path))
                if issues:
                    raise ValueError(issues)
                md = fmpy.read_model_description(str(path))
                refs = {v.name: v.valueReference for v in md.modelVariables}
                target = str(Path(directory)/name)
                fmpy.extract(str(path), unzipdir=target)
                slave = FMU2Slave(guid=md.guid, unzipDirectory=target,
                    modelIdentifier=md.coSimulation.modelIdentifier, instanceName=name)
                slave.instantiate()
                instances.append((slave, refs))
                if name == 'StageA':
                    slave.setReal([refs['directGain']], [d])
                slave.setupExperiment(startTime=0., stopTime=STOP, tolerance=1e-12)
                slave.enterInitializationMode()
                slave.setReal([refs['u']], [initial_input])
                slave.exitInitializationMode()
            (a, ar), (b, br) = instances
            x, y = a.getReal([ar['x'], ar['y']])
            z = b.getReal([br['z']])[0]
            rows = [dict(time=0., x=x, z=z, y=y)]
            for n in range(round(STOP/h)):
                # Freeze BOTH input values before advancing either slave.
                a.setReal([ar['u']], [z])
                b.setReal([br['u']], [y])
                for slave, _ in (list(reversed(instances)) if reverse else instances):
                    slave.doStep(currentCommunicationPoint=n*h, communicationStepSize=h)
                x, y = a.getReal([ar['x'], ar['y']])
                z = b.getReal([br['z']])[0]
                rows.append(dict(time=(n+1)*h, x=x, z=z, y=y))
            write_csv(output, rows)
            for slave, _ in instances:
                slave.terminate()
        finally:
            for slave, _ in reversed(instances):
                slave.freeInstance()


def fix_initialization(source):
    """Local generated-wrapper correction; preserve the pinned importer itself."""
    match = re.search(r'^    (FMI2SetReal\(instance, valueReferences=\{\s*\d+\s*\}, nValues=1, values=\{ pre\(u\) \}\);)[ \t]*$', source, re.M)
    if not match:
        raise ValueError('Unexpected input setter in generated wrapper')
    setter = match.group(1)
    source = source[:match.start()] + source[match.end():]
    marker = '  FMI2EnterInitializationMode(instance);'
    if source.count(marker) != 1:
        raise ValueError('Unexpected initialization layout')
    source = source.replace(marker, marker+'\n\n  '+setter.replace('pre(u)', 'u_start'))
    marker = '    if time >= startTime + communicationStepSize then'
    if source.count(marker) != 1:
        raise ValueError('Unexpected step layout')
    return source.replace(marker, marker+'\n      '+setter)


def coupled_source(class_name, a_name, b_name):
    return f'''within ;
model {class_name}
  parameter Real communicationStep = 0.0125;
  parameter Real directGain = 0.25;
  {a_name} a(communicationStepSize=communicationStep, directGain=directGain,
    u_start=0.5, tolerance=1e-12, stopTime={MODELICA_STOP});
  {b_name} b(communicationStepSize=communicationStep,
    u_start=1+0.5*directGain, tolerance=1e-12, stopTime={MODELICA_STOP});
  output Real x = a.x;
  output Real z = b.z;
  output Real y = a.y;
equation
  a.u = b.z;
  b.u = a.y;
  annotation(experiment(StartTime=0,StopTime={MODELICA_STOP},Interval=0.0125,Tolerance=1e-10),
    __OpenModelica_simulationFlags(s="dassl", variableFilter="x|z|y"));
end {class_name};
'''


def rebuild_with_input_restart(original, root, execute, cmake, tiny_initial_step=False, elapsed_clock=False):
    """Rebuild only this FMU's runtime copy; no installed runtime mutation."""
    if tiny_initial_step and elapsed_clock:
        raise ValueError('Choose one experimental clock policy')
    name = original.stem
    folder = root/('runtime-'+name)
    unpacked, build = folder/'unpacked', folder/'build'
    unpacked.mkdir(parents=True)
    with zipfile.ZipFile(original) as z:
        z.extractall(unpacked)
    runtime = unpacked/'sources/fmi-export/fmu2_model_interface.c'
    before = runtime.read_text()
    start = before.index('fmi2Status fmi2SetReal(')
    end = before.index('fmi2Status fmi2SetInteger(', start)
    block = before[start:end]
    needle = '    if (setReal(comp, vr[i], value[i]) != fmi2OK)'
    if block.count(needle) != 1:
        raise ValueError('Unexpected fmi2SetReal source layout')
    insertion = '''    /* Local coupled-CS repair: a changed held input invalidates CVODE history. */
    if (comp->type == fmi2CoSimulation && comp->state == model_state_cs_step_complete &&
        mapInputReference2InputNumber(vr[i]) != (fmi2ValueReference)-1 && getReal(comp, vr[i]) != value[i])
      comp->solverInfo->didEventStep = 1;
'''
    after = before[:start]+block.replace(needle, insertion+needle)+before[end:]
    runtime.write_text(after)
    patch = folder/'input-restart.patch'
    patch.write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile='a/fmu2_model_interface.c', tofile='b/fmu2_model_interface.c')))
    tiny_metadata = {}
    if tiny_initial_step:
        tiny_metadata = runpy.run_path(str(Path(__file__).with_name('patch-tiny-initial-step.py')))['apply'](
            unpacked/'sources/simulation/solver/cvode_solver.c')
        (folder/'tiny-initial-step.patch').write_text(tiny_metadata.pop('patch_text'))
    elapsed_metadata = {}
    if elapsed_clock:
        elapsed_metadata = runpy.run_path(str(Path(__file__).with_name('patch-elapsed-clock.py')))['apply'](unpacked/'sources')
        (folder/'elapsed-clock.patch').write_text(elapsed_metadata.pop('patch_text'))
    execute([cmake, '-S', unpacked/'sources', '-B', build, '-G', 'Ninja',
        '-DCMAKE_POLICY_VERSION_MINIMUM=3.5', '-DCMAKE_C_COMPILER=/usr/bin/clang',
        '-DCMAKE_OSX_ARCHITECTURES=arm64', '-DCMAKE_OSX_DEPLOYMENT_TARGET=27.2'],
        folder, folder/'configure.log')
    execute([cmake, '--build', build, '--parallel', '4', '--target', 'create_fmu'],
        folder, folder/'build.log')
    rebuilt = folder/(name+'.fmu')
    if not rebuilt.is_file():
        raise ValueError('Rebuilt FMU is missing')
    return rebuilt, dict(original_sha256=sha(original), rebuilt_sha256=sha(rebuilt),
        patch=str(patch), patch_sha256=sha(patch), before_sha256=hashlib.sha256(before.encode()).hexdigest(),
        after_sha256=sha(runtime), scope='Changed real inputs in this freshly exported CS FMU only',
        input_guard='unsigned-invalid-sentinel-v2', tiny_initial_step=tiny_metadata, elapsed_clock=elapsed_metadata)


def gui_source(root):
    source = coupled_source('Coupled_FMI_CS', 'ImportedStageA', 'ImportedStageB')
    blocks = []
    for name in ['StageA', 'StageB']:
        block = (root/'import'/('Imported'+name+'.mo')).read_text().replace('within ;', '', 1)
        blocks.append(block.replace('modelica://Imported'+name+'/Resources', str(root/'import/Resources')))
    source = source.replace('model Coupled_FMI_CS\n', 'model Coupled_FMI_CS\n'+'\n'.join(blocks)+'\n')
    return source.replace('__OpenModelica_simulationFlags(',
        '__OpenModelica_commandLineOptions="--numProcs=4",\n    __OpenModelica_simulationFlags(')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--base', type=Path, default=Path.home()/'Developer/om-macos-build')
    parser.add_argument('--install', type=Path)
    parser.add_argument('--modelica-fmi', type=Path)
    parser.add_argument('--app', type=Path, help='GUI app protected during a packaged-prefix test')
    parser.add_argument('--restart-input-solver', action='store_true',
        help='Rebuild the new FMUs with the local changed-input CVODE restart repair')
    parser.add_argument('--tiny-initial-step', action='store_true', help='Opt-in FMU-local tiny startup interval experiment')
    parser.add_argument('--elapsed-clock', action='store_true', help='Opt-in FMU-local elapsed-clock experiment')
    args = parser.parse_args()
    if args.elapsed_clock and (args.tiny_initial_step or not args.restart_input_solver):
        parser.error("--elapsed-clock requires --restart-input-solver and excludes --tiny-initial-step")
    if args.tiny_initial_step and not args.restart_input_solver:
        parser.error('--tiny-initial-step requires --restart-input-solver')
    root, base = args.root.resolve(), args.base.resolve()
    root.mkdir(parents=True, exist_ok=False)
    prefix = (args.install or base/'install-gui-v1.27.2-apple-04').resolve()
    package = (args.modelica_fmi or base/'cs-repair-20261101-01/install-modelica-fmi/FMI').resolve()
    env = os.environ.copy()
    env['OPENMODELICAHOME'] = str(prefix)
    env['PATH'] = os.environ.get('OM_VALIDATION_PATH', '/opt/homebrew/opt/make/libexec/gnubin:/opt/homebrew/bin:'+env['PATH'])
    report = dict(status='RUNNING', root=str(root), commands=[], cases=[], native=[],
        comparison_stop=STOP, modelica_simulation_stop=MODELICA_STOP,
        stop_note='Run half the smallest communication step past t=5 so accumulated sample-clock rounding cannot omit its final event. Compare only 0..5.',
        criteria=dict(host_and_recurrence_max_abs=HOST_LIMIT, native_max_abs=1e-7,
          convergence_ratio_range=[1.7, 2.3], finest_continuous_max_abs=.005),
        initialization_fix='Generated wrappers only: set u_start during Initialization Mode; skip t=0 Step Mode setter.')
    app = args.app or prefix/'Applications/OMEdit-QtFix.app'
    protected = [prefix/'bin/omc', app/'Contents/MacOS/OMEdit',
        package/'Resources/Library/darwin64/libModelicaFMI.dylib']
    # Prior GUI examples are protected when present, but are not build inputs.
    prior_examples = [base/'user-models/SMIB_FMI_CS_Only.mo', base/'user-models/SMIB_FMI_CS.mo']
    report['prior_examples_absent'] = [str(p) for p in prior_examples if not p.exists()]
    protected.extend(p for p in prior_examples if p.exists())
    report['protected_hashes_before'] = {str(p): sha(p) for p in protected}

    def execute(argv, cwd, log, timeout=180):
        print('Running '+log.name, flush=True)
        record = dict(argv=[str(x) for x in argv], cwd=str(cwd), log=str(log))
        report['commands'].append(record)
        with log.open('w') as f:
            result = subprocess.run(record['argv'], cwd=cwd, env=env, stdout=f,
                stderr=subprocess.STDOUT, timeout=timeout)
        record['exit'] = result.returncode
        save(root/'summary.json', report)
        if result.returncode:
            raise RuntimeError(f'Exit {result.returncode}: {log}')

    try:
        cmake = shutil.which('cmake', path=env['PATH'])
        if args.restart_input_solver and cmake is None:
            raise ValueError('CMake not found on selected validation PATH')
        report['cmake'] = cmake
        export = root/'export'
        export.mkdir()
        source = PROJECT/'models/CoupledCSReference.mo'
        shutil.copy2(source, export/source.name)
        (export/'export.mos').write_text('''loadModel(Modelica,{"4.0.0"}); getErrorString();
loadFile("CoupledCSReference.mo"); getErrorString();
setCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode"); getErrorString();
buildModelFMU(CoupledCSReference.StageA,version="2.0",fmuType="cs",fileNamePrefix="StageA",platforms={"static"}); getErrorString();
buildModelFMU(CoupledCSReference.StageB,version="2.0",fmuType="cs",fileNamePrefix="StageB",platforms={"static"}); getErrorString();
buildModel(CoupledCSReference.Monolithic,startTime=0,stopTime=5,numberOfIntervals=400,tolerance=1e-10,method="dassl",outputFormat="csv",variableFilter="x|z|y"); getErrorString();
''')
        execute([prefix/'bin/omc', 'export.mos'], export, export/'export.log')
        prepare = runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        report['fmus'] = {}
        report['runtime_repairs'] = {}
        imported = root/'import'
        imported.mkdir()
        for name in ['StageA', 'StageB']:
            original, compatible = export/(name+'.fmu'), root/(name+'_ARM64.fmu')
            if args.restart_input_solver:
                original, report['runtime_repairs'][name] = rebuild_with_input_restart(original, root, execute, cmake, tiny_initial_step=args.tiny_initial_step, elapsed_clock=args.elapsed_clock)
            metadata = prepare(original, compatible)
            with zipfile.ZipFile(original) as z:
                xml = ET.fromstring(z.read('modelDescription.xml'))
                if xml.find('ModelExchange') is not None or xml.find('CoSimulation') is None:
                    raise ValueError('Expected genuine CS-only interfaces')
                metadata['co_simulation'] = xml.find('CoSimulation').attrib
                metadata['model_structure'] = ET.tostring(xml.find('ModelStructure'), encoding='unicode')
                metadata['variables'] = [v.attrib | {'type': list(v)[0].attrib} for v in xml.find('ModelVariables')]
            report['fmus'][name] = metadata
            generated = imported/('Imported'+name+'.mo')
            execute([package/'Resources/Library/darwin64/modelica-fmi', compatible, generated],
                imported, imported/(name+'-import.log'))
            original_text = generated.read_text()
            shutil.copy2(generated, imported/(generated.name+'.original'))
            generated.write_text(fix_initialization(original_text))
        (imported/'CoupledFMU.mo').write_text(coupled_source('CoupledFMU', 'ImportedStageA', 'ImportedStageB'))
        (imported/'build.mos').write_text(f'''loadModel(Modelica,{{"4.0.0"}}); getErrorString();
loadFile("{package}/package.mo"); getErrorString();
loadFile("ImportedStageA.mo"); loadFile("ImportedStageB.mo"); loadFile("CoupledFMU.mo"); getErrorString();
setCommandLineOptions("--numProcs=4");
buildModel(CoupledFMU,startTime=0,stopTime=5,numberOfIntervals=400,tolerance=1e-10,method="dassl",outputFormat="csv",variableFilter="x|z|y"); getErrorString();
''')
        execute([prefix/'bin/omc', 'build.mos'], imported, imported/'build.log')
        for d in [0., .25]:
            native_csv = root/f'native-{d}.csv'
            execute([export/'CoupledCSReference.Monolithic', f'-override=directGain={d}', '-r='+str(native_csv)],
                export, root/f'native-{d}.log', 60)
            native = read_grid(native_csv, STEPS[-1])
            native_errors = errors(native, [exact(r['time'], d) for r in native])
            report['native'].append(dict(directGain=d, errors=native_errors, csv_sha256=sha(native_csv)))
            if max(native_errors.values()) > 1e-7:
                raise ValueError('Native result disagrees with exact continuous solution')
            for h in STEPS:
                entry = dict(directGain=d, step=h, hosts={})
                report['cases'].append(entry)
                grids = {}
                for host in ['fmpy', 'modelica-fmi']:
                    name = f'{host}-d{d}-h{h}'
                    csv_path = root/(name+'.csv')
                    argv = ([sys.executable, Path(__file__).resolve(), '--worker', root, str(h), str(d), csv_path]
                        if host == 'fmpy' else [imported/'CoupledFMU',
                           f'-override=communicationStep={h},directGain={d}', f'-stepSize={h}',
                           f'-stopTime={MODELICA_STOP}', '-r='+str(csv_path)])
                    execute(argv, imported, root/(name+'.log'), 60)
                    grid = read_grid(csv_path, h)
                    grids[host] = grid
                    rec_error = errors(grid, recurrence(h, d))
                    entry['hosts'][host] = dict(csv=str(csv_path), csv_sha256=sha(csv_path), points=len(grid),
                        continuous_errors=errors(grid, [exact(r['time'], d) for r in grid]),
                        recurrence_errors=rec_error,
                        native_errors=errors(grid, read_grid(native_csv, h)))
                    if max(rec_error.values()) > HOST_LIMIT:
                        raise ValueError(f'{name}: sampled recurrence mismatch {rec_error}')
                entry['host_errors'] = errors(grids['fmpy'], grids['modelica-fmi'])
                if max(entry['host_errors'].values()) > HOST_LIMIT:
                    raise ValueError('Hosts disagree')
                save(root/'summary.json', report)
        report['convergence'] = []
        for d in [0., .25]:
            for host in ['fmpy', 'modelica-fmi']:
                cases = [r for r in report['cases'] if r['directGain'] == d]
                measures = [max(r['hosts'][host]['continuous_errors'].values()) for r in cases]
                ratios = [a/b for a, b in zip(measures, measures[1:])]
                passed = all(1.7 <= r <= 2.3 for r in ratios) and measures[-1] <= .005
                report['convergence'].append(dict(directGain=d, host=host,
                    errors=measures, ratios=ratios, passed=passed))
                if not passed:
                    raise ValueError('Expected first-order step convergence failed')
        # One reversed slave-execution order and one fresh repeat at finest h.
        report['repeats'] = []
        for d in [0., .25]:
            case = next(c for c in report['cases'] if c['directGain']==d and c['step']==STEPS[-1])
            for host in ['fmpy', 'modelica-fmi']:
                for n in [2, 3]:
                    output = root/f'{host}-d{d}-repeat{n}.csv'
                    argv = ([sys.executable, Path(__file__).resolve(), '--worker', root, str(STEPS[-1]), str(d), output]
                        + (['reverse'] if n==3 else []) if host=='fmpy' else [imported/'CoupledFMU',
                            f'-override=communicationStep={STEPS[-1]},directGain={d}', f'-stepSize={STEPS[-1]}',
                            f'-stopTime={MODELICA_STOP}', '-r='+str(output)])
                    execute(argv, imported, output.with_suffix('.log'), 60)
                    equal = sha(output) == case['hosts'][host]['csv_sha256']
                    report['repeats'].append(dict(host=host,directGain=d,repeat=n,identical=equal,
                        csv=str(output), csv_sha256=sha(output), reversed_fmpy_step_order=(host=='fmpy' and n==3)))
                    if not equal:
                        raise ValueError('Repeat differs')
        report['source_sha256'] = sha(source)
        report['protected_unchanged'] = all(sha(p)==report['protected_hashes_before'][str(p)] for p in protected)
        if not report['protected_unchanged']:
            raise ValueError('Protected baseline changed')
        report['linked_libraries'] = subprocess.check_output(['otool', '-L', str(imported/'CoupledFMU')], text=True)
        (root/'Coupled_FMI_CS.mo').write_text(gui_source(root))
        report['gui_example'] = str(root/'Coupled_FMI_CS.mo')
        report['status'] = 'PASS'
    except Exception as error:
        report.update(status='FAIL', error=str(error))
        raise
    finally:
        save(root/'summary.json', report)
        print(json.dumps({k:v for k,v in report.items() if k in ['status','error','root']}, indent=2))


if __name__ == '__main__':
    if len(sys.argv) in [6, 7] and sys.argv[1] == '--worker':
        fmpy_worker(Path(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]),
            Path(sys.argv[5]), reverse=len(sys.argv)==7)
    else:
        main()
