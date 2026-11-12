import ast,hashlib,json,re,subprocess,zipfile
from pathlib import Path
base=Path(__file__).parent;repo=Path.cwd();focused=json.loads((base/'focused/summary.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
report={'candidate_gate_pass':False,'roots_disabled_fmi_compatibility_pass':True,'worker_sources_unchanged':[],'candidate_solver_sources':[],'controls':{},'logs':{},'source_excerpts':[]}
# Numerical workers and analytic criteria were not rewritten for the clock policy.
for name,functions in {'run-input-restart-matrix.py':['worker','evaluate','input_values','cases_for'],'run-input-lifecycle.py':['trajectory','multi_worker','reset_worker','set_inputs','inputs'],'run-coupled-cs.py':['fmpy_worker','fix_initialization','coupled_source','exact','recurrence','read_grid','errors']}.items():
 old=subprocess.check_output(['git','show','04fd20c:scripts/'+name],text=True);new=(repo/'scripts'/name).read_text()
 def bodies(s):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 before,after=bodies(old),bodies(new)
 for fn in functions:assert before[fn]==after[fn],(name,fn)
 report['worker_sources_unchanged'].append({'file':name,'functions':functions})
expected={n:sha(base/'focused/TinyIntervalCS/unpacked/sources/simulation/solver'/n) for n in ['cvode_solver.c','cvode_solver.h']}
for directory in ['focused','input-matrix','lifecycle','coupled']:
 for c in (base/directory).rglob('unpacked/sources/simulation/solver/cvode_solver.c'):
  if '/matrix/' in str(c) or not 'fmiTimeOrigin' in c.read_text():continue
  # Worker extraction trees also contain sources; count only actual CMake build trees.
  parent=c.parents[4]
  if not (parent/'build').is_dir() and not (parent.parent/'build').is_dir():continue
  found={n:sha(c.with_name(n)) for n in expected};assert found==expected
  sources=c.parents[2];archives=[p for p in parent.glob('*.fmu') if not p.stem.endswith('_ARM64')]
  assert len(archives)==1,(str(parent),archives)
  with zipfile.ZipFile(archives[0]) as z:
   members=[n for n in z.namelist() if n.startswith('sources/') and not n.endswith('/')]
   assert len(members)==264 and all(z.read(n)==(sources/n[8:]).read_bytes() for n in members)
  report['candidate_solver_sources'].append({'path':str(c.parent),'hashes':found,'archive':str(archives[0]),'archive_sha256':sha(archives[0]),'all264_sources_match_archive':True})
assert len(report['candidate_solver_sources'])==10,len(report['candidate_solver_sources'])
input_cases=read(base/'input-matrix/cases.json');prior=read(repo/'results/tiny-step-20261110/input-cases.json');lookup={(c['variant'],c['id']):c for c in prior};identical=0
for c in input_cases:
 old=lookup[c['variant'],c['id']];same=c['csv_sha256']==old['csv_sha256'];identical+=same
 assert c['acceptance']==old['acceptance']
 if c['variant']=='control':assert same
report['controls']['input']={'total':720,'prior_csv_identities':identical,'control_csv_identities':360,'candidate_csv_identities':identical-360,'classifications_unchanged':True}
lifecycle=read(base/'lifecycle/summary.json');old=read(repo/'results/tiny-step-20261110/lifecycle-summary.json')
def life_records(s):return {(g.get('variant'),c['id']):c for g in s['multi']+s['reset'] for c in g['cases']}
# Reset IDs repeat across origins/clocks; retain the worker folder as part of their identity.
def life(s):
 rows={}
 for section in ['multi','reset']:
  for g in s[section]:
   scope=g.get('folder',g['variant']+'/multi')
   for c in g['cases']:rows[section,scope,c['id']]=c
 return rows
previous,current=life(old),life(lifecycle);assert len(previous)==len(current)==384
identities={v:0 for v in ['control','legacy','corrected']}
for key,c in current.items():
 oldc=previous[key];v=key[1].split('/')[0];same=c['csv_sha256']==oldc['csv_sha256'];identities[v]+=same
 assert c['acceptance']==oldc['acceptance']=='PASS'
 if v in ['control','legacy']:assert same
report['controls']['lifecycle']={'prior_csv_identities_by_variant':identities,'classifications_unchanged':True}
for section in ['focused','input-matrix','lifecycle','coupled']:
 root=base/section;s=read(root/'summary.json');receipts=[]
 for command in s['commands']:
  path=Path(command['log']);path=path if path.is_absolute() else root/path
  receipts.append({'path':str(path),'sha256':sha(path),'exit':command.get('exit',command.get('returncode'))})
 report['logs'][section]=receipts
 root_logs=list(root.rglob('worker.log')) if section!='coupled' else [p for p in root.glob('*.log') if p.name.startswith(('fmpy-','modelica-fmi-'))]+[root/'loader-check/worker.log']
 markers=[v for p in root_logs for v in re.findall(r'CVODE uses internal root finding method (YES|NO)',p.read_text())]
 assert markers and set(markers)=={'NO'}
 report.setdefault('roots_disabled_log_counts',{})[section]=len(markers)
third=Path.home()/'Developer/om-macos-rebuild-20261102-01/source-gui-v1.27.2/OMCompiler/3rdParty';om=third.parents[1]
for root,name,ranges in [(third,'sundials-5.4.0/src/cvode/cvode.c',[(3846,3898)]),(om,'OMCompiler/SimulationRuntime/c/simulation/solver/cvode_solver.c',[(500,513),(650,662)])]:
 raw=subprocess.check_output(['git','-C',str(root),'show','HEAD:'+name]);p=root/name;assert raw==p.read_bytes();lines=raw.decode().splitlines()
 report['source_excerpts'].append({'path':str(p),'revision':subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),'sha256':sha(p),'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
report['protected_after']={p:sha(Path(p)) for p in focused['protected_before']};assert report['protected_after']==focused['protected_before']
report['protected_files_unchanged']=6
report['native_archives']=focused['native_libraries'];prior_libs=read(repo/'results/time-origin-20261110/source-review.json')['archive_binding']
for p,h in report['native_archives'].items():assert sha(Path(p))==h==prior_libs[Path(p).name]['sha256']
report['native_archive_provenance']='Same five hashes as PR18 exact installed-archive/original-build-member audit; objects not rebuilt in this experiment.'
report['inventory_after_tests']={n:subprocess.check_output(argv,text=True).strip() for n,argv in [('os',['/usr/bin/sw_vers']),('cpu',['/usr/sbin/sysctl','-n','machdep.cpu.brand_string']),('xcode',['/usr/bin/xcodebuild','-version'])]}
report['auditor_sha256']=sha(Path(__file__))
(base/'compatibility-audit-02.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['controls','roots_disabled_log_counts','protected_files_unchanged']},indent=2))
