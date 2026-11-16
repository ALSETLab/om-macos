#!/usr/bin/env python3
"""Stage the explicit GUI/exporter patches on a fresh verified local checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PROJECT=Path(__file__).resolve().parents[1]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,required=True);a=parser.parse_args();root=a.root.resolve();original=root/'source-v1.27.2';source=root/'source-gui-v1.27.2';logs=root/'logs/gui-v1.27.2-apple-04'
    if source.exists() or logs.exists() or not original.is_dir():parser.error('Requires fresh verified CLI-named checkout and absent GUI outputs')
    checkout=json.loads((root/'source-checkout.json').read_text());assert checkout['status']=='PASS'
    pins=json.loads((PROJECT/'research/SOURCE-PINS-v1.27.2.json').read_text())
    for item in [dict(path='.',commit=pins['commit']),*pins['submodules']]:
        p=original/item['path'];assert subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()==item['commit'];assert not subprocess.check_output(['git','-C',str(p),'status','--porcelain']).strip()
    original.rename(source);logs.mkdir(parents=True)
    patches=['patches/'+n for n in ['v1.27.2-guard-omsicpp.patch','v1.27.2-arm64-target-detection.patch','v1.27.2-macos-ffi-rpath.patch','v1.27.2-omedit-cmake-bundle.patch','v1.27.2-omedit-macos-rhi.patch']]+['research/discrete-output-candidate.patch']
    report=dict(status='RUNNING',renamed_fresh_checkout={'from':str(original),'to':str(source)},checkout_report_sha256=sha(root/'source-checkout.json'),script_sha256=sha(__file__),patches={p:sha(PROJECT/p) for p in patches})
    try:
        for patch in patches:
            subprocess.run(['git','-C',str(source),'apply','--check',str(PROJECT/patch)],check=True)
            subprocess.run(['git','-C',str(source),'apply',str(PROJECT/patch)],check=True)
        subprocess.run(['git','-C',str(source),'diff','--check'],check=True)
        diff=subprocess.check_output(['git','-C',str(source),'diff'])
        plist=source/'OMEdit/OMEditGUI/Info.cmake.plist.in'
        extra=subprocess.run(['git','diff','--no-index','--','/dev/null',str(plist)],stdout=subprocess.PIPE);assert extra.returncode==1
        (logs/'source-patches-before-configure.patch').write_bytes(diff+extra.stdout)
        report['source_diff_sha256']=sha(logs/'source-patches-before-configure.patch');report['added_plist_sha256']=sha(plist)
        (logs/'submodules.txt').write_bytes(subprocess.check_output(['git','-C',str(source),'submodule','status','--recursive']))
        (logs/'stage-source.exit').write_text('0\n');report['status']='PASS'
    except Exception as error:report.update(status='FAIL',error=repr(error));raise
    finally:(root/'gui-source.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS: five accepted GUI patches plus isolated exporter candidate')

if __name__=='__main__':main()
