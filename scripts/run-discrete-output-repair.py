#!/usr/bin/env python3
"""Collect paired compiler exports and FMI output/derivative observations."""
import argparse,csv,hashlib,json,math,os,runpy,shutil,subprocess,sys,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def require(v,m):
    if not v:raise ValueError(m)
def worker(fmu,out):
    import fmpy
    from fmpy.fmi2 import FMU2Slave
    slave=None;report=dict(status='RUNNING',fmu_sha256=sha(fmu),fmpy_version=fmpy.__version__,derivatives=[])
    try:
        md=fmpy.read_model_description(str(fmu));variables={v.name:v for v in md.modelVariables};require(md.coSimulation is not None,'CS interface absent')
        selected=[variables[n] for n in ['x','y','u','eventCount','eventStamp','eventInput'] if n in variables]
        continuous=[v for v in md.modelVariables if v.type=='Real' and v.causality=='output' and v.variability=='continuous']
        report['variables']=[dict(name=v.name,reference=v.valueReference,type=v.type,causality=v.causality,variability=v.variability) for v in selected];report['continuous_outputs']=[v.name for v in continuous];report['maxOutputDerivativeOrder']=md.coSimulation.maxOutputDerivativeOrder
        fmpy.extract(str(fmu),unzipdir=str(out/'unpacked'));slave=FMU2Slave(guid=md.guid,unzipDirectory=str(out/'unpacked'),modelIdentifier=md.coSimulation.modelIdentifier,instanceName='repair')
        slave.instantiate(loggingOn=True);slave.setupExperiment(startTime=0,stopTime=1.75,tolerance=1e-12);slave.enterInitializationMode()
        for v in selected:
            if v.causality=='input':slave.setReal([v.valueReference],[1.])
        slave.exitInitializationMode();previous=0.
        with (out/'trajectory.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,['point','end',*[v.name for v in selected]],lineterminator='\n');writer.writeheader()
            for end in [0.,.25,.75,1.25,1.75]:
                if end:require(previous+(end-previous)==end,'Noncontiguous step');slave.doStep(currentCommunicationPoint=previous,communicationStepSize=end-previous)
                values={v.name:(slave.getInteger if v.type=='Integer' else slave.getReal)([v.valueReference])[0] for v in selected};require(all(math.isfinite(x) for x in values.values()),'Nonfinite observation');writer.writerow(dict(point=previous,end=end,**values));stream.flush()
                for v in continuous:
                    try:
                        value=slave.getRealOutputDerivatives([v.valueReference],[1])[0];require(math.isfinite(value),'Nonfinite derivative');report['derivatives'].append(dict(time=end,name=v.name,value=value))
                    except Exception as e:report['derivatives'].append(dict(time=end,name=v.name,exception=repr(e)))
                save(out/'result.json',report);previous=end
        slave.terminate();report['status']='COMPLETED'
    except Exception as e:report.update(status='FAIL',exception=repr(e))
    finally:
        if slave:
            try:slave.freeInstance()
            except Exception:pass
        if (out/'trajectory.csv').exists():report['csv_sha256']=sha(out/'trajectory.csv')
        save(out/'result.json',report)
    return report['status']!='COMPLETED'
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['root','compiler','app']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();compiler=a.compiler.resolve();app=a.app.resolve();require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT),'Fresh external root required');root.mkdir(parents=True)
    build=json.loads((compiler/'summary.json').read_text());require(build['status']=='BUILT_PAIRED_MODULES','Compiler build incomplete');spec=json.loads((PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_text());require(sha(PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json')==build['spec_sha256'],'Frozen build spec differs')
    inputs=[Path(__file__),PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json',PROJECT/'scripts/prepare-arm64-fmu.py',*[PROJECT/'models/discrete-output'/(n+'.mo') for n in spec['models']]]
    report=dict(status='RUNNING',inputs={str(x.relative_to(PROJECT)):sha(x) for x in inputs},build_summary_sha256=sha(compiler/'summary.json'),commands=[],cases=[],workers=[],protected_before={p:sha(Path(p)) for p in build['protected_before']})
    baseenv=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',CMAKE_GENERATOR='Ninja',PYTHONDONTWRITEBYTECODE='1',DYLD_PRINT_LIBRARIES='1')
    def execute(argv,cwd,log,env,timeout=240):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as f:
            try:code=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
            except subprocess.TimeoutExpired:code='TIMEOUT'
        report['commands'].append(dict(argv=list(map(str,argv)),exit=code,log=str(log.relative_to(root)),sha256=sha(log)));save(root/'summary.json',report);return code
    try:
        for variant in spec['variants']:
            prefix=Path(build['variants'][variant]['prefix']);require(sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib')==build['variants'][variant]['compiler_sha256'],'Compiler changed')
            env=dict(baseenv,PATH=str(prefix/'bin')+':/usr/bin:/bin:/usr/sbin:/sbin',OPENMODELICAHOME=str(prefix),OPENMODELICALIBRARY=str(app/'Contents/Resources/libraries'))
            cases=[dict(model=m,route=r,repeat=False) for m in spec['models'] for r in spec['routes']]+[dict(model=spec['repeat_model'],route='cs',repeat=True)]
            for case in cases:
                model=case['model'];folder=root/variant/(model+'-'+case['route']+('-repeat' if case['repeat'] else ''));folder.mkdir(parents=True);shutil.copy2(PROJECT/'models/discrete-output'/(model+'.mo'),folder/(model+'.mo'))
                command=f'simulate({model},startTime=0,stopTime=1.75,numberOfIntervals=14,tolerance=1e-12,outputFormat="csv");' if case['route']=='native' else f'buildModelFMU({model},version="2.0",fmuType="{case["route"]}",fileNamePrefix="{model}",platforms={{"static"}});'
                mos=f'loadFile("{model}.mo"); getErrorString();\ncheckModel({model}); getErrorString();\nsetCommandLineOptions("--numProcs=4 --fmuCMakeBuild=true --fmuRuntimeDepends=modelica --fmiFlags=s:cvode -d=bltdump,failtrace"); getErrorString();\n{command} getErrorString();\n';(folder/'run.mos').write_text(mos);code=execute([prefix/'bin/omc','run.mos'],folder,folder/'compiler.log',env)
                artifact=folder/(model+('_res.csv' if case['route']=='native' else '.fmu'));log=(folder/'compiler.log').read_text();entry=dict(variant=variant,case=case,folder=str(folder.relative_to(root)),exit=code,artifact_exists=artifact.exists(),state_selection_failure='IndexReduction.dynamicStateSelectionWork failed' in log,compiler_loaded=str(prefix/'lib/omc/libOpenModelicaCompiler.dylib') in log,compiler_sha256=build['variants'][variant]['compiler_sha256'])
                if artifact.exists():
                    entry['artifact_sha256']=sha(artifact)
                    if case['route']!='native':
                        generated=folder/'generated';generated.mkdir()
                        with zipfile.ZipFile(artifact) as z:
                            xml=z.read('modelDescription.xml');(generated/'modelDescription.xml').write_bytes(xml);tree=ET.fromstring(xml);entry['metadata']=dict(interfaces={k:tree.find(k).attrib for k in ['ModelExchange','CoSimulation'] if tree.find(k) is not None},variables=[dict(**v.attrib,type=v[0].tag,attributes=v[0].attrib) for v in tree.find('ModelVariables')])
                            for suffix in ['_FMU.c','_model.h','_05evt.c']:
                                name='sources/'+model+suffix
                                if name in z.namelist():(generated/(model+suffix)).write_bytes(z.read(name))
                        entry['generated']={f.name:sha(f) for f in generated.iterdir()}
                report['cases'].append(entry);save(root/'summary.json',report)
            prepare=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare']
            for entry in [x for x in report['cases'] if x['variant']==variant and x['case']['route']=='cs']:
                model=entry['case']['model'];folder=root/entry['folder'];out=folder/'fmpy';out.mkdir()
                if not entry['artifact_exists']:report['workers'].append(dict(folder=entry['folder'],variant=variant,status='SKIPPED_MISSING_FMU'));continue
                alias=prepare(folder/(model+'.fmu'),out/(model+'_ARM64.fmu'));code=execute([sys.executable,Path(__file__).resolve(),'--worker',out/(model+'_ARM64.fmu'),out],out,out/'worker.log',env,30);result=json.loads((out/'result.json').read_text()) if (out/'result.json').exists() else dict(status='MISSING');report['workers'].append(dict(folder=entry['folder'],variant=variant,exit=code,alias=alias,**result));save(root/'summary.json',report)
        report['status']='COLLECTED_REPAIR'
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:
        report['protected_after']={p:sha(Path(p)) for p in build['protected_before']};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps(dict(status=report['status'],cases=len(report['cases']),artifacts=sum(c['artifact_exists'] for c in report['cases']),workers_completed=sum(x['status']=='COMPLETED' for x in report['workers']),workers_skipped=sum(x['status']=='SKIPPED_MISSING_FMU' for x in report['workers'])),indent=2))
if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--worker':sys.exit(worker(Path(sys.argv[2]),Path(sys.argv[3])))
    main()
