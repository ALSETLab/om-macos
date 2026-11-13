import hashlib,json,os,runpy,subprocess,sys
from pathlib import Path
P=Path('/Users/USER/Developer/om-macos-discrete-output-20261112');R=Path(__file__).resolve().parent
prepare=runpy.run_path(str(P/'scripts/prepare-arm64-fmu.py'))['prepare'];report={'workers':[],'runner_sha256':hashlib.sha256((P/'scripts/run-discrete-output.py').read_bytes()).hexdigest()}
for model in ['DiscreteStamp','ImplicitStamp']:
 source=R/'matrix'/(model+'-cs-default');out=source/'followup';out.mkdir();alias=prepare(source/(model+'.fmu'),out/(model+'_ARM64.fmu'))
 argv=[sys.executable,str(P/'scripts/run-discrete-output.py'),'--worker',str(out/(model+'_ARM64.fmu')),model,str(out)]
 with (out/'worker.log').open('w') as f:
  result=subprocess.run(argv,stdout=f,stderr=subprocess.STDOUT,timeout=30,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
 data=json.loads((out/'result.json').read_text());report['workers'].append(dict(folder=str(out.relative_to(R)),exit=result.returncode,alias=alias,argv=argv,log_sha256=hashlib.sha256((out/'worker.log').read_bytes()).hexdigest(),**data))
(R/'followup.json').write_text(json.dumps(report,indent=2)+'\n');print([(x['folder'],x['status']) for x in report['workers']])
