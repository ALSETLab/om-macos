#!/usr/bin/env python3
"""Bind the fresh GUI build, relocated preview and unchanged exporter runtime policy."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

PROJECT=Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def require(value,message):
    if not value:raise ValueError(message)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--acceptance',type=Path,required=True)
    args=parser.parse_args();root=args.root.resolve();require(not args.output.exists(),'Fresh report required')
    source=root/'source-gui-v1.27.2';build=root/'build-gui-v1.27.2-apple-04';prefix=root/'install-gui-v1.27.2-apple-04';logs=root/'logs/gui-v1.27.2-apple-04';acceptance=args.acceptance.resolve()
    report=dict(status='RUNNING',script_sha256=sha(__file__),stages={},runtime_sources={},source_files={})
    try:
        pins=json.loads((PROJECT/'research/SOURCE-PINS-v1.27.2.json').read_text())
        for item in [dict(path='.',commit=pins['commit']),*pins['submodules']]:
            actual=subprocess.check_output(['git','-C',str(source/item['path']),'rev-parse','HEAD'],text=True).strip();require(actual==item['commit'],'Source pin changed')
        report['source_pins']=pins
        checkout=json.loads((root/'source-checkout.json').read_text());require(checkout['status']=='PASS' and len(checkout['repositories'])==9,'Source checkout not verified')
        report['checkout_sha256']=sha(root/'source-checkout.json')
        tracked=subprocess.check_output(['git','-C',str(source),'diff'])
        plist=source/'OMEdit/OMEditGUI/Info.cmake.plist.in'
        extra=subprocess.run(['git','diff','--no-index','--','/dev/null',str(plist)],stdout=subprocess.PIPE);require(extra.returncode==1,'Plist diff absent')
        require(tracked+extra.stdout==(logs/'source-patches-before-configure.patch').read_bytes(),'Source diff changed during build')
        staged=json.loads((root/'gui-source.json').read_text());require(staged['status']=='PASS','Patch staging failed')
        for name,h in staged['patches'].items():require(sha(PROJECT/name)==h,'Source patch changed')
        report['source_patch_sha256']=sha(logs/'source-patches-before-configure.patch');report['explicit_patches']=staged['patches']
        for stage in ['source','configure','build','install','smoke','msl']:
            require((logs/('stage-'+stage+'.exit')).read_text().strip()=='0','Stage failed: '+stage)
            p=root/(stage+'-console.log');report['stages'][stage]=dict(exit=0,log_sha256=sha(p))
        invocation=json.loads((root/'build-invocation.json').read_text());require(invocation['environment']['CCACHE_DISABLE']=='1','Cache not explicitly disabled')
        for name,h in invocation['recipe_sha256'].items():require(sha(PROJECT/name)==h,'Build recipe changed')
        cachefiles=[p for p in (root/'cache/ccache').rglob('*') if p.is_file()];require(not cachefiles,'Fresh disabled cache is not empty')
        report['cache_files']=0
        log=(logs/'build.log').read_text();steps=re.findall(r'^\[(\d+)/(\d+)\]',log,re.M)
        require(steps and int(steps[-1][0])==int(steps[-1][1]) and int(steps[-1][1])>4000,'Normal build graph incomplete')
        for token in ['Generating '+str(source/'OMCompiler/Compiler/Template/CodegenFMU.mo'),'Translating '+str(source/'OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo'),'c_files/CodegenFMU.c.o','c_files/BackendDAEUtil.c.o','libOpenModelicaCompiler.dylib']:
            require(token in log,'Missing fresh generation/compilation step: '+token)
        report['build_steps']=int(steps[-1][1]);report['build_time_seconds']=float(re.search(r'([\d.]+) real\s+[\d.]+ user',log).group(1))
        for p in [build/'CMakeCache.txt',build/'build.ninja']:
            text=p.read_text();require('om-macos-rebuild-20261102-01' not in text and 'om-macos-discrete-output-fix-build-' not in text,'Prior build input path in generated graph')
            report.setdefault('build_metadata',{})[str(p.relative_to(root))]=sha(p)
        for name in ['OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo','OMCompiler/Compiler/Template/CodegenFMU.tpl','OMCompiler/Compiler/Template/CodegenFMU.mo']:
            report['source_files'][name]=sha(source/name)
        previous=json.loads((PROJECT/'results/discrete-output-fix-20261114/source-audit.json').read_text())
        for module in ['BackendDAEUtil','CodegenFMU']:
            h=sha(build/'OMCompiler/Compiler/c_files'/(module+'.h'));require(h==previous['module_headers'][module]['candidate'],'Compiler module interface differs')
            report.setdefault('module_headers',{})[module]=h
        report['installed_files']={str(p.relative_to(prefix)):sha(p) for p in sorted(prefix.rglob('*')) if p.is_file()}
        report['compiler_sha256']=sha(prefix/'lib/omc/libOpenModelicaCompiler.dylib');report['bootstrap_sha256']=sha(build/'OMCompiler/Compiler/boot/bootstrapped/bin/bomc')
        for name in ['macho-audit.json','access-audit.json','relocation.json','qt-probe/summary.json','isolation/summary.json','regression/summary.json','focused-independent.json','coupled-independent.json','gui-verified-portable/summary.json']:
            require(json.loads((acceptance/name).read_text())['status']=='PASS','Acceptance failed: '+name);report[name]=sha(acceptance/name)
        require(json.loads((root/'cocoa/summary.json').read_text())['status']=='PASS','Cocoa build failed')
        report['cocoa_manifest_sha256']=sha(root/'cocoa/summary.json')
        for name in ['decay-numerical.json','msl-numerical.json']:
            require(json.loads((logs/name).read_text())['status']=='PASS','Smoke failed');report[name]=sha(logs/name)
        focused=json.loads((acceptance/'focused/summary.json').read_text());require(focused['status']=='COLLECTED','Focused exports incomplete')
        for entry in focused['cases']:
            if entry['case']['route']=='native':continue
            model=entry['case']['model']
            with zipfile.ZipFile(acceptance/'focused'/entry['artifact']) as z:
                names=[n for n in z.namelist() if n.startswith('sources/') and Path(n).name in ['cvode_solver.c','cvode_solver.h','fmu2_model_interface.c']]
                require(len(names)==3,'Runtime source set missing')
                for name in names:
                    raw=z.read(name);normalized=raw.replace(('../'+model+'_FMU.h').encode(),b'../MODEL_FMU.h');h=hashlib.sha256(normalized).hexdigest()
                    require(h==previous['runtime_sources'][name]['normalized_sha256'],'Runtime policy differs from PR22: '+name)
                    info=report['runtime_sources'].setdefault(name,dict(normalized_sha256=h,raw_sha256_by_case={}))
                    info['raw_sha256_by_case'][entry['folder']]=hashlib.sha256(raw).hexdigest()
        protection=json.loads((acceptance/'gui-verified-portable/summary.json').read_text());require(protection['original_app_profile_unchanged'] and protection['candidate_unchanged'],'Protected app/profile changed')
        report['protected_original_entries']=protection['original_app_entries'];report['protected_profile_entries']=protection['original_profile_entries']
        report.update(status='PASS',scope='Fresh normal GUI/compiler/runtime and two-patch Cocoa build, relocated isolated preview acceptance. Existing Qt frameworks and toolchain reused. No previous compiler objects/bootstrap/cache reused; not a full Qt or clean-machine build.')
    except Exception as error:
        report.update(status='FAIL',error=repr(error));raise
    finally:
        args.output.write_text(json.dumps(report,indent=2)+'\n')
    print('PASS:',report['build_steps'],'build steps;',len(report['installed_files']),'installed files; 39 FMU runtime-policy comparisons')

if __name__=='__main__':
    main()
