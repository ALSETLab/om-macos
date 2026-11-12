#!/usr/bin/env python3
"""Isolate the translated root callback's binary64 physical-time plateau."""
import argparse,csv,hashlib,itertools,json,subprocess
from decimal import Decimal,localcontext
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def D(v):return Decimal.from_float(float(v))
def main():
 p=argparse.ArgumentParser()
 for n in ['root','focused']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();root=a.root.resolve();assert not root.exists();root.mkdir();old=json.loads((a.focused/'summary.json').read_text());source=PROJECT/'research/cvode-root-clock-controls.c'
 report=dict(status='RUNNING',source_sha256=sha(source),runner_sha256=sha(Path(__file__)),commands=[],cases=[],libraries=old['native_libraries'])
 def execute(argv,name):
  log=root/(name+'.log');out=root/(name+'.csv')
  with log.open('w') as err,out.open('w') as stream:code=subprocess.run(list(map(str,argv)),stdout=stream,stderr=err,timeout=60).returncode
  report['commands'].append(dict(argv=list(map(str,argv)),exit=code,log=log.name,log_sha256=sha(log),output=out.name,output_sha256=sha(out)));return code
 for path,h in report['libraries'].items():assert sha(Path(path))==h
 code=execute(['/usr/bin/clang','-O2','-arch','arm64','-I',a.focused/'TinyIntervalCS/unpacked/sources/sundials',source,*report['libraries'],'-lm','-o',root/'probe'],'compile');assert code==0
 with localcontext() as ctx:
  ctx.prec=50
  for origin,mode in itertools.product([0.,1024.],[0,1,2]):
   name=f's{origin}-mode{mode}';code=execute([root/'probe',origin,1,mode],name);data=list(csv.DictReader((root/(name+'.csv')).open()));previous=D(origin);x=Decimal('.5');worst=Decimal(0)
   for i,row in enumerate(data):
    end=D(row['physical']);u=Decimal(1) if row['phase']=='0' else Decimal(-1);x+=(1+u)*(end-previous)+(end*end-previous*previous)/2048;worst=max(worst,abs(D(row['state'])-x));previous=end
    if i==0:assert int(row['flag'])==2 and abs(end-D(origin)-Decimal('.03125'))<Decimal('1e-10')
   expected_failure=origin==1024. and mode==1
   assert code==(2 if expected_failure else 0) and len(data)==(1 if expected_failure else 3)
   assert worst<=D(2e-7)
   log=(root/(name+'.log')).read_text();trace=[dict(zip(['local','physical','value'],map(float,l.split(',')[1:]))) for l in log.splitlines() if l.startswith('ROOT_EVAL,')]
   plateau=[(a,b) for a,b in zip(trace,trace[1:]) if a['local']!=b['local'] and a['physical']==b['physical'] and a['value']==b['value']==0.]
   if expected_failure:assert plateau and 'CVODE flag=-22' in log
   if mode==1:assert (root/(name+'.csv')).read_bytes()==(a.focused/'native'/f's{origin}-root1.csv').read_bytes()
   report['cases'].append(dict(origin=origin,mode=['absolute','translated-physical-root','translated-local-root'][mode],exit=code,complete=not expected_failure,points=len(data),max_abs=str(worst),plateau_pairs=plateau,csv=name+'.csv',csv_sha256=sha(root/(name+'.csv'))))
 report.update(status='VERIFIED_DIAGNOSIS',original_candidate_gate_pass=False,binary_sha256=sha(root/'probe'))
 (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'cases':len(report['cases']),'preserved_failures':1},indent=2))
if __name__=='__main__':main()
