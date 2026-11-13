#!/usr/bin/env python3
"""Collect the frozen discrete-output exporter matrix without modifying the compiler."""
import argparse,csv,hashlib,json,math,os,runpy,shutil,subprocess,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
PROJECT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def require(value,message):
    if not value:raise ValueError(message)
def case_id(case):return '-'.join(case[k] for k in ['model','route','policy'])+('-repeat' if case.get('repeat') else '')
def worker(fmu,model,out):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    report=dict(status='RUNNING',fmu_sha256=sha(fmu),fmpy_version=fmpy.__version__,observations=[]);slave=None
    try:
        md=fmpy.read_model_description(str(fmu));vs={v.name:v for v in md.modelVariables};v=vs['y'];require(md.coSimulation is not None,'No CS interface')
        fmpy.extract(str(fmu),unzipdir=str(out/'unpacked'))
        slave=FMU2Slave(guid=md.guid,unzipDirectory=str(out/'unpacked'),modelIdentifier=md.coSimulation.modelIdentifier,instanceName='discrete_output')
        slave.instantiate(loggingOn=True);slave.setupExperiment(startTime=0.,stopTime=1.75,tolerance=1e-12);slave.enterInitializationMode()
        if 'u' in vs and vs['u'].causality=='input':slave.setReal([vs['u'].valueReference],[1.])
        slave.exitInitializationMode()
        report.update(variable=dict(name=v.name,type=v.type,causality=v.causality,variability=v.variability),maxOutputDerivativeOrder=md.coSimulation.maxOutputDerivativeOrder,derivative_observations=[])
        with (out/'trajectory.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,['point','end','y'],lineterminator='\n');writer.writeheader();previous=0.
            for end in [0.,.25,.75,1.25,1.75]:
                if end:slave.doStep(currentCommunicationPoint=previous,communicationStepSize=end-previous)
                y=(slave.getInteger if v.type=='Integer' else slave.getReal)([v.valueReference])[0]
                require(math.isfinite(y),'Nonfinite value');writer.writerow(dict(point=previous,end=end,y=y));stream.flush()
                expected=(0. if end<.5 else 1.) if model in ['DiscreteInput','LocalInput','ImplicitInput','ParameterCapture','StateInput','OutputStateInput'] else (-1. if end<.5 else 2.) if model=='OutputStateConstant' else end if model=='ContinuousOutput' else (0 if end<.5 else 1 if end<1.5 else 2) if model=='IntegerCounter' else (-1. if end<.5 else .5 if end<1.5 else 1.5)
                report['observations'].append(dict(end=end,y=y,expected=expected,error=abs(y-expected)))
                if model=='ContinuousOutput':
                    try:
                        derivative=slave.getRealOutputDerivatives([v.valueReference],[1])[0]
                        report['derivative_observations'].append(dict(end=end,value=derivative,expected=1.,pass_=math.isfinite(derivative) and abs(derivative-1.)<=2e-7))
                    except Exception as e:report['derivative_observations'].append(dict(end=end,exception=repr(e),pass_=False))
                save(out/'result.json',report);previous=end
        slave.terminate();report['status']='PASS' if all(o['error']<=2e-7 for o in report['observations']) else 'NUMERICAL_FAILURE'
    except Exception as e:report.update(status='FAIL',exception=repr(e))
    finally:
        if slave is not None:
            try:slave.freeInstance()
            except Exception:pass
        if (out/'trajectory.csv').exists():report['csv_sha256']=sha(out/'trajectory.csv')
        save(out/'result.json',report)
    return report['status']!='PASS'
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ['root','app']:parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--spec',type=Path,default=PROJECT/'research/DISCRETE-OUTPUT-MATRIX.json')
    a=parser.parse_args();root=a.root.resolve();app=a.app.resolve();prefix=app/'Contents/Resources/omc';libraries=app/'Contents/Resources/libraries';spec_path=a.spec.resolve();spec=json.loads(spec_path.read_text())
    require(not root.exists() and not root.is_relative_to(PROJECT) and not root.is_relative_to(app) and 'Dropbox' not in root.parts,'Fresh external output root required');root.mkdir(parents=True)
    protected=[prefix/'bin/omc',prefix/'lib/omc/libOpenModelicaFMIRuntimeC.a',app/'Contents/MacOS/OMEdit',app/'Contents/MacOS/OMEdit.bin',*[libraries/'FMI/Resources/Library/darwin64'/n for n in ['modelica-fmi','libModelicaFMI.dylib']]]
    inputs=[Path(__file__),spec_path,PROJECT/'scripts/prepare-arm64-fmu.py',*sorted((PROJECT/'models/discrete-output').glob('*.mo'))]
    report=dict(status='RUNNING',cases=[],workers=[],commands=[],inputs={str(p.relative_to(PROJECT)):sha(p) for p in inputs},protected_before={str(p):sha(p) for p in protected},base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=PROJECT,text=True).strip())
    env=dict(os.environ,OPENMODELICAHOME=str(prefix),OPENMODELICALIBRARY=str(libraries),PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',CMAKE_GENERATOR='Ninja',PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,timeout=240):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as stream:
            try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout).returncode
            except subprocess.TimeoutExpired:code='TIMEOUT'
        report['commands'].append(dict(argv=list(map(str,argv)),exit=code,log=str(log.relative_to(root)),sha256=sha(log)));save(root/'summary.json',report);return code
    try:
        execute([prefix/'bin/omc','--version'],root,root/'version.log')
        for case in spec['cases']:
            model=case['model'];name=case_id(case);folder=root/name;folder.mkdir();source=PROJECT/'models/discrete-output'/(model+'.mo');shutil.copy2(source,folder/source.name)
            options='--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode -d=bltdump,failtrace'
            if case['policy']=='disable-output-derivatives':options+=' --preOptModules-=introduceOutputRealDerivatives'
            if case['policy']=='force-output-derivatives':options+=' --preOptModules+=introduceOutputRealDerivatives'
            command=f'simulate({model},startTime=0,stopTime={spec["stop"]},numberOfIntervals={spec["intervals"]},tolerance={spec["tolerance"]},outputFormat="csv");' if case['route']=='native' else f'buildModelFMU({model},version="2.0",fmuType="{case["route"]}",fileNamePrefix="{model}",platforms={{"static"}});'
            mos=f'loadFile("{model}.mo"); getErrorString();\ncheckModel({model}); getErrorString();\nprint("FLATTEN_BEGIN\\n");\ninstantiateModel({model}); getErrorString();\nprint("FLATTEN_END\\n");\nsetCommandLineOptions("{options}"); getErrorString();\n{command} getErrorString();\n'
            (folder/'run.mos').write_text(mos);code=execute([prefix/'bin/omc','run.mos'],folder,folder/'compiler.log')
            artifact=folder/(model+('_res.csv' if case['route']=='native' else '.fmu'));log=(folder/'compiler.log').read_text();present=artifact.exists();entry=dict(case=case,folder=name,exit=code,artifact_exists=present,artifact_sha256=sha(artifact) if present else None,dynamic_state_selection_failure='IndexReduction.dynamicStateSelectionWork failed' in log,backend_error='Error:' in log,log_sha256=sha(folder/'compiler.log'))
            generated=folder/'generated';generated.mkdir()
            if present and case['route']!='native':
                with zipfile.ZipFile(artifact) as z:
                    xml=z.read('modelDescription.xml');(generated/'modelDescription.xml').write_bytes(xml);tree=ET.fromstring(xml)
                    entry['metadata']=dict(interfaces={kind:tree.find(kind).attrib for kind in ['ModelExchange','CoSimulation'] if tree.find(kind) is not None},variables=[dict(**v.attrib,type=v[0].tag,attributes=v[0].attrib) for v in tree.find('ModelVariables')],derivatives=[v.attrib for v in tree.findall('ModelStructure/Derivatives/Unknown')])
                    for member in z.namelist():
                        p=Path(member)
                        if p.parent==Path('sources') and p.name.startswith(model) and p.suffix in ['.c','.h']:(generated/p.name).write_bytes(z.read(member))
            elif present:
                for p in folder.glob(model+'*.c'):shutil.copy2(p,generated/p.name)
            entry['generated']={str(p.relative_to(folder)):sha(p) for p in sorted(generated.iterdir())};report['cases'].append(entry);save(root/'summary.json',report)
        prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
        for case in spec['workers']:
            name=case_id(case);folder=root/name;model=case['model'];out=folder/'fmpy';out.mkdir();fmu=folder/(model+'.fmu')
            if not fmu.exists():report['workers'].append(dict(folder=name,status='SKIPPED_MISSING_FMU'));continue
            alias=prepare(fmu,out/(model+'_ARM64.fmu'));code=execute([sys.executable,Path(__file__).resolve(),'--worker',out/(model+'_ARM64.fmu'),model,out],out,out/'worker.log',30)
            result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING');report['workers'].append(dict(folder=name,exit=code,alias=alias,**result));save(root/'summary.json',report)
        report['status']='COLLECTED_FINDINGS'
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:
        report['protected_after']={str(p):sha(p) for p in protected};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],compiler_cases=len(report['cases']),artifacts=sum(x['artifact_exists'] for x in report['cases']),state_selection_failures=sum(x['dynamic_state_selection_failure'] for x in report['cases']),workers=[dict(folder=x['folder'],status=x['status']) for x in report['workers']]),indent=2))
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='--worker':sys.exit(worker(Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4])))
    main()
