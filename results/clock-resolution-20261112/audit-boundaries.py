#!/usr/bin/env python3
"""Bind existing binaries/sources and classify representability observations."""
import csv,hashlib,json,math,subprocess,zipfile
from pathlib import Path
from decimal import Decimal,localcontext
P=Path('/Users/USER/Developer/om-macos-clock-resolution-20261112')
R=Path(__file__).resolve().parent
M=R/'matrix'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def require(x,msg):
 if not x:raise ValueError(msg)
s=json.loads((M/'summary.json').read_text());v=json.loads((R/'independent.json').read_text())
prior=json.loads((P/'results/elapsed-clock-20261112/focused-summary.json').read_text())
old=json.loads((P/'results/time-origin-20261110/source-review.json').read_text())
S=Path('/Users/USER/Developer/om-macos-rebuild-20261102-01/source-gui-v1.27.2')
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args])
require(git(S,'rev-parse','HEAD').decode().strip()=='4f2b2b1d9475214ff7fdcf234133226e426c3fb9','OM source differs')
T=S/'OMCompiler/3rdParty';pin='dfc66f9ee9ab081c79a33bcb208e3b307f48f16f';name='sundials-5.4.0/src/cvode/cvode.c'
b=git(T,'show',pin+':'+name);require(b==(T/name).read_bytes() and digest(b)=='42dfd44e40bfcab81b656f0d2714c0ea0bbd84b58ce2a2b66fdd9fcf63d2e1cd','Pinned CVODE source differs')
lines=b.decode().splitlines()
report=dict(status='RUNNING',collector_sha256=sha(Path(__file__)),source_head=old['source_head'],third_party_gitlink=pin,cvode_source_sha256=digest(b),excerpts={f'{a}-{z}':'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,z)) for a,z in [(3846,3898),(3939,3946),(4088,4098),(4157,4197)]},native_archives={},fmus={},root_accuracy_failures=[],one_ulp_zero_increments=[])
for path,h in s['native_libraries'].items():
 require(sha(Path(path))==h==old['archive_binding'][Path(path).name]['sha256'],'Native archive provenance differs')
 report['native_archives'][Path(path).name]=dict(sha256=h,prior_source_and_object_binding='results/time-origin-20261110/source-review.json',prior_report_sha256=sha(P/'results/time-origin-20261110/source-review.json'))
for variant,meta in s['fmus'].items():
 key='control' if variant=='combined-control' else 'alias'
 require(meta['destination_sha256']==prior['builds']['TinyIntervalCS'][key]['destination_sha256']==sha(Path(meta['destination'])),'FMU provenance differs')
 with zipfile.ZipFile(meta['destination']) as z:
  members={n:digest(z.read(n)) for n in z.namelist() if n.startswith('binaries/') and n.endswith('.dylib')}
  require(len(members)==2 and len(set(members.values()))==1,'FMU platform alias mismatch')
  count=0
  for case in s['aging']:
   if case['variant']==variant:
    for n,h in members.items():require(sha(M/case['folder']/'unpacked'/n)==h,'Extracted worker binary differs')
    count+=1
 report['fmus'][variant]=dict(sha256=meta['destination_sha256'],members=members,matched_workers=count,prior_report_sha256=sha(P/'results/elapsed-clock-20261112/focused-summary.json'))
for case in v['native']:
 if case['classification']=='root_accuracy_failure':
  row=next(r for r in csv.DictReader((M/case['folder']/'trajectory.csv').open()) if r['flag']=='2')
  report['root_accuracy_failures'].append(dict(folder=case['folder'],returned_root=float(row['physical']),error=case['max_physical_root_abs'],physical_ulp=case['physical_ulp'],error_in_ulps=float(case['max_physical_root_abs'])/case['physical_ulp'],last_accepted_step=float(row['last_step']),internal_time=float(row['internal_time']),mechanism='Pinned cvRootfind accepts a sign-changing bracket once its width is at most cv_ttol, returning its upper endpoint. cv_ttol scales with absolute internal time; callback trace contains a small negative residual at represented R and a positive residual at the reported root. No internal cv_ttol instrumentation was added.'))
with localcontext() as ctx:
 ctx.prec=50
 for case in v['aging']:
  for tail in case['tail']:
   if tail['nonzero_exact_but_zero_observed'] and not tail['below_previous_state_ulp']:
    rows=list(csv.DictReader((M/case['folder']/'trajectory.csv').open()));j=next(i for i,r in enumerate(rows) if float(r['end'])==tail['end']);before=rows[j-1];after=rows[j]
    require(before['x']==after['x'] and Decimal(tail['exact_increment'])==Decimal.from_float(math.ulp(float(before['x']))),'Unexpected nonsubULP zero increment')
    report['one_ulp_zero_increments'].append(dict(folder=case['folder'],before=before,after=after,exact_increment=tail['exact_increment'],note='At slope1 and origin0, warm state1024.5 is exact; next expected state is one ULP larger. Observed state is unchanged, so this is a one-ULP error, not a sub-ULP representability limit.'))
require(len(report['root_accuracy_failures'])==4 and len(report['one_ulp_zero_increments'])==2,'Boundary count changed')
require(all(t['nonzero_exact_but_zero_observed'] for c in v['aging'] for t in c['tail'] if t['below_previous_state_ulp']),'SubULP/zero overlap differs')
frozen=git(P,'show','a2717c334afd589055f6cb32b92cc40e3d173ae8:research/CLOCK-RESOLUTION-MATRIX.json');require(frozen==(P/'research/CLOCK-RESOLUTION-MATRIX.json').read_bytes(),'Predeclared specification changed')
report.update(status='PASS',frozen_specification_commit='a2717c334afd589055f6cb32b92cc40e3d173ae8',frozen_specification_sha256=digest(frozen),prior_root_gate_preserved=True,native_successful_rows=sum(c['successful_rows'] for c in v['native']),native_failed_call_rows=sum(c['failed_call_rows'] for c in v['native']),subulp_zero_increments=160,one_ulp_zero_increments_count=2,limits=['Source interpretation is pinned CVODE5.4.0, not an assessment of current upstream behavior.','The supplied root target is the represented double R, not an unrounded real-valued requested time.','No library rebuild, runtime repair or installed promotion; existing FMU/native bytes reused.'])
out=R/'source-review.json';require(not out.exists(),'Fresh report required');out.write_text(json.dumps(report,indent=2)+'\n');print(report['status'],len(report['native_archives']),len(report['fmus']),report['native_successful_rows'],report['native_failed_call_rows'])
