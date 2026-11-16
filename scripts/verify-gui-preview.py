#!/usr/bin/env python3
"""Collect and independently verify manual GUI outputs from the isolated preview."""
import argparse,csv,hashlib,json,math,os,re,runpy,shutil,subprocess
from decimal import Decimal,localcontext
from pathlib import Path
from xml.etree import ElementTree as ET
import zipfile

PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(v,m):
    if not v:raise ValueError(m)
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def snapshot(root):
    return {str(p.relative_to(root)):dict(symlink=os.readlink(p)) if p.is_symlink() else dict(sha256=sha(p)) for p in sorted(root.rglob('*')) if p.is_symlink() or p.is_file()}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ['root','base','profile','python','session-logs']:parser.add_argument('--'+n,type=Path,required=True)
    parser.add_argument('--output',type=Path,help='Fresh output directory; defaults to ROOT/gui-verified')
    a=parser.parse_args();root=a.root.resolve();out=(a.output or root/'gui-verified').resolve();require(not out.exists(),'Fresh GUI verification output required');out.mkdir()
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),numerical=[],gui_observations='Recorded separately from direct computer use; this script checks artifacts, not UI appearance.')
    try:
        work=a.profile/'work';app=root/'Moved Preview/OpenModelica 1.27.2 Preview.app'
        for name in ['PreviewDecay_gui1.csv','PreviewDecay_gui2.csv','PreviewDecay_gui3.csv','PreviewDecay_cold.csv']:
            source=work/'PreviewDecay'/name;shutil.copy2(source,out/name);rows=list(csv.DictReader(source.open()))
            require(len(rows)==102 and float(rows[0]['time'])==0 and float(rows[-1]['time'])==1,'Decay grid differs')
            require(all(math.isfinite(float(v)) for row in rows for v in row.values()),'Nonfinite GUI decay')
            error=max(abs(float(row['x'])-math.exp(-float(row['time']))) for row in rows);require(error<1e-6,'Decay bound')
            require(source.read_bytes()==(root/'gui-first/PreviewDecay_gui1.csv').read_bytes(),'GUI repeat differs')
            report['numerical'].append(dict(file=name,sha256=sha(source),points=len(rows),max_abs=error,identical_to_first=True))
        edited=root/'gui-inputs/PreviewDecay.mo';require('Edited and saved in the isolated GUI preview' in edited.read_text(),'Saved GUI edit absent')
        shutil.copy2(edited,out/edited.name)
        original=PROJECT/'models/discrete-output/ResetOutputStamp.mo'
        require(original.read_bytes()==(root/'gui-inputs/ResetOutputStamp.mo').read_bytes(),'Minimal model changed')
        shutil.copy2(original,out/original.name)
        native=work/'ResetOutputStamp/ResetOutputStamp_gui.csv';shutil.copy2(native,out/native.name)
        require(native.read_bytes()==(root/'focused/ResetOutputStamp-native/ResetOutputStamp_res.csv').read_bytes(),'GUI/native focused CSV differs')
        fmu=work/'ResetOutputStamp.fmu';shutil.copy2(fmu,out/fmu.name)
        generated=out/'generated';generated.mkdir()
        with zipfile.ZipFile(fmu) as z:
            for n in ['modelDescription.xml','sources/ResetOutputStamp_FMU.c','sources/ResetOutputStamp_model.h','sources/ResetOutputStamp_05evt.c','resources/ResetOutputStamp_flags.json']:(generated/Path(n).name).write_bytes(z.read(n))
            xml=ET.fromstring(z.read('modelDescription.xml'));require(xml.get('fmiVersion')=='2.0' and xml.find('CoSimulation') is not None and xml.find('ModelExchange') is None,'Not FMI2 CS-only')
            require(json.loads(z.read('resources/ResetOutputStamp_flags.json'))['s']=='cvode','GUI solver selection differs')
            vs={v.get('name'):v for v in xml.find('ModelVariables')};require(vs['y'].get('variability')=='discrete' and vs['y'].get('causality')=='output','Discrete metadata missing')
            text=z.read('sources/ResetOutputStamp_FMU.c').decode();body=re.search(r'fmi2ValueReference mapOutputReference2RealOutputDerivatives\([^)]*\)\s*\{(.*?)\n\}',text,re.S).group(1)
            mapping={int(k):int(v) for k,v in re.findall(r'case (\d+): return (-?\d+);',body)}
            require(set(mapping)=={int(vs['x'].get('valueReference'))} and int(vs['y'].get('valueReference')) not in mapping,'Discrete derivative included')
            report['fmu']=dict(source=str(fmu),sha256=sha(fmu),default_experiment=xml.find('DefaultExperiment').attrib,interface=xml.find('CoSimulation').attrib,derivative_map=mapping,flags=json.loads(z.read('resources/ResetOutputStamp_flags.json')))
        fmpy=out/'fmpy';fmpy.mkdir()
        alias=runpy.run_path(str(PROJECT/'scripts/prepare-arm64-fmu.py'))['prepare'](out/fmu.name,fmpy/'ResetOutputStamp_ARM64.fmu')
        command=[str(a.python.absolute()),str(PROJECT/'scripts/run-discrete-output-repair.py'),'--worker',str(fmpy/'ResetOutputStamp_ARM64.fmu'),str(fmpy)]
        with (fmpy/'worker.log').open('w') as log:subprocess.run(command,env=dict(os.environ,DYLD_PRINT_LIBRARIES='1',PYTHONDONTWRITEBYTECODE='1'),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=30)
        worker=json.loads((fmpy/'result.json').read_text());require(worker['status']=='COMPLETED','GUI FMU worker failed')
        require((fmpy/'trajectory.csv').read_bytes()==(root/'focused/ResetOutputStamp-cs/fmpy/trajectory.csv').read_bytes(),'GUI/focused FMI CSV differs')
        reference=runpy.run_path(str(PROJECT/'scripts/verify-discrete-output.py'))['native_reference']
        spec=json.loads((PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json').read_text())
        with localcontext() as c:
            c.prec=50;maximum=Decimal(0)
            rows=list(csv.DictReader((fmpy/'trajectory.csv').open()));require([float(x['end']) for x in rows]==spec['worker_endpoints'],'FMI endpoints differ')
            for row in rows:
                t=Decimal.from_float(float(row['end']));ref=reference('ResetOutputStamp',t,int(t>=Decimal('.5'))+int(t>=Decimal('1.5')))
                maximum=max(maximum,*[abs(Decimal.from_float(float(row[k]))-ref[k]) for k in ['x','y']])
            require(maximum<=Decimal(str(spec['numerical_max_abs'])),'Independent FMI bound')
            require(len(worker['derivatives'])==5 and all(d.get('value')==1 and d['name']=='x' for d in worker['derivatives']),'GUI derivative API differs')
        with zipfile.ZipFile(alias['destination']) as z:
            names=[n for n in z.namelist() if n.startswith('binaries/') and n.endswith('.dylib')];require(len(names)==2 and z.read(names[0])==z.read(names[1]),'Alias bytes differ')
            loaded=[n for n in names if re.search(r'^dyld\[\d+\]: <[^>]+> '+re.escape(str(fmpy/'unpacked'/n))+r'$',(fmpy/'worker.log').read_text(),re.M)];require(len(loaded)==1,'Actual GUI FMU binary not bound')
            require((fmpy/'unpacked'/loaded[0]).read_bytes()==z.read(loaded[0]),'Loaded binary differs')
        report['fmu'].update(alias=alias,worker_command=command,independent_points=len(rows),max_abs=str(maximum),derivative_values=5,loaded_binary=loaded[0],focused_csv_identical=True)
        logs=a.session_logs.resolve()
        for n in ['omeditcommunication.log','omeditcommands.mos']:shutil.copy2(logs/n,out/n)
        loaded=[]
        for name in ['gui-loaded-first.log','gui-loaded-cold.log']:
            text=(root/name).read_text();paths=[s[1:] for s in text.splitlines() if s.startswith('n')]
            expected=['Contents/MacOS/OMEdit.bin','Contents/Resources/omc/lib/omc/libOpenModelicaCompiler.dylib','Contents/PlugIns/platforms/libqcocoa.dylib','Contents/Frameworks/QtCore.framework/Versions/A/QtCore']
            require(all(str(app/p) in paths for p in expected),'GUI loaded wrong images')
            qt=[p for p in paths if re.search(r'/Qt\w+\.framework/',p)];require(qt and all(p.startswith(str(app)+'/') for p in qt),'Mixed Qt runtime')
            loaded.append(dict(log=name,pid=next(s[1:] for s in text.splitlines() if s.startswith('p')),image_sha256={p:sha(app/p) for p in expected},bundled_qt_images=len(set(qt))))
        require(loaded[0]['pid']!=loaded[1]['pid'],'Cold launch reused PID');report['loaded_sessions']=loaded
        before=json.loads((a.base/'protected-before.json').read_text())
        app_after=snapshot(Path(before['app']));profile_after=snapshot(Path(before['profile']))
        require(app_after==before['app_files'] and profile_after==before['profile_files'],'Original app or profile changed')
        candidate_before=json.loads((root/'candidate-before.json').read_text())
        candidate_after={str(p.relative_to(app)):dict(link=os.readlink(p)) if p.is_symlink() else dict(sha256=sha(p),mode=oct(p.stat().st_mode&0o777)) for p in sorted(app.rglob('*')) if p.is_file() or p.is_symlink()}
        require(candidate_before==candidate_after,'Candidate payload/symlinks/modes changed during acceptance')
        with (out/'signature-final.log').open('w') as log:subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',app],stdout=log,stderr=subprocess.STDOUT,check=True)
        report.update(status='PASS',original_app_entries=len(app_after),original_profile_entries=len(profile_after),original_app_profile_unchanged=True,candidate_entries=len(candidate_after),candidate_unchanged=True,native_reset_points=len(list(csv.DictReader(native.open()))),native_reset_focused_identical=True)
    except Exception as e:report.update(status='FAIL',error=repr(e));raise
    finally:save(out/'summary.json',report)
    print(json.dumps({k:v for k,v in report.items() if k not in ['fmu','loaded_sessions','numerical']},indent=2))
if __name__=='__main__':main()
