import difflib,hashlib,json,re,subprocess,zipfile
from pathlib import Path
P=Path('/Users/USER/Developer/om-macos-discrete-output-fix-20261114');R=Path(__file__).resolve().parent;B=R/'compiler';S=Path('/Users/USER/Developer/om-macos-rebuild-20261102-01/source-gui-v1.27.2');OLD=Path('/Users/USER/Developer/om-macos-rebuild-20261102-01/build-gui-v1.27.2-apple-04');pin='4f2b2b1d9475214ff7fdcf234133226e426c3fb9'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(S),*args])
b=json.loads((B/'summary.json').read_text());s=json.loads((R/'tests/summary.json').read_text());report=dict(status='RUNNING',collector_sha256=sha(Path(__file__)),source_commit=pin,files=[],module_headers={},runtime_sources={},native_pair_identities=0,fmi_pair_identities=0)
files={'OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo':[(1840,1875)],'OMCompiler/Compiler/BackEnd/BackendVariable.mo':[(932,960)],'OMCompiler/Compiler/SimCode/SimCodeVar.mo':[(85,105)],'OMCompiler/Compiler/SimCode/SimCodeUtil.mo':[(9980,9990),(10018,10028),(10065,10075),(10112,10122)],'OMCompiler/Compiler/Template/CodegenFMU.tpl':[(1280,1297)]}
for name,ranges in files.items():
 raw=git('show',pin+':'+name);assert raw==(S/name).read_bytes();lines=raw.decode().splitlines();report['files'].append(dict(source=name,sha256=digest(raw),matches_git=True,excerpts={f'{a}-{z}':'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,z)) for a,z in ranges}))
control=b['variants']['control']['source_after'];candidate=b['variants']['candidate']['source_after'];changed=sorted(k for k in set(control)|set(candidate) if control.get(k)!=candidate.get(k));assert changed==['BackendDAEUtil.mo','Template/CodegenFMU.mo','Template/CodegenFMU.tpl'];report['source_changes']=changed
portable=''
for rel,name in [('BackendDAEUtil.mo','OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo'),('Template/CodegenFMU.tpl','OMCompiler/Compiler/Template/CodegenFMU.tpl')]:
 old=git('show',pin+':'+name);assert old==(B/'control/source'/rel).read_bytes();new=(B/'candidate/source'/rel).read_bytes();portable+=''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile='a/'+name,tofile='b/'+name))
patch=P/'research/discrete-output-candidate.patch';assert not patch.exists() or patch.read_text()==portable;patch.write_text(portable);result=subprocess.run(['git','apply','--check',str(patch)],cwd=S,capture_output=True,text=True);assert result.returncode==0;report['source_patch_sha256']=sha(patch);report['source_patch_applicability']='PASS on unchanged pinned target files; no patch applied to original source'
# Only the eligibility match may differ after removing generated diagnostic source paths.
a=(B/'control/source/Template/CodegenFMU.mo').read_text();c=(B/'candidate/source/Template/CodegenFMU.mo').read_text()
for variant in ['control','candidate']:
 path=str(B/variant/'source/Template/CodegenFMU.tpl');a=a.replace(path,'CodegenFMU.tpl');c=c.replace(path,'CodegenFMU.tpl')
assert a.replace('SimCodeVar.SIMVAR(name = i_name, type_ = DAE.T_REAL(varLst = _)),\n           a_FMUType,','SimCodeVar.SIMVAR(name = i_name, type_ = DAE.T_REAL(varLst = _), isDiscrete = false),\n           a_FMUType,')==c
(R/'generated-template-semantic.patch').write_text(''.join(difflib.unified_diff(a.splitlines(True),c.splitlines(True),fromfile='control/CodegenFMU.mo',tofile='candidate/CodegenFMU.mo')))
for module in ['BackendDAEUtil','CodegenFMU']:
 paths=[B/v/'c_files'/(module+'.h') for v in ['control','candidate']]+[OLD/'OMCompiler/Compiler/c_files'/(module+'.h')];hashes=[sha(p) for p in paths];assert len(set(hashes))==1;report['module_headers'][module]=dict(control=hashes[0],candidate=hashes[1],original_build=hashes[2],identical=True)
# The recipe's original_link_inputs inventory also contains the previous link output.
old_output=str(OLD/'OMCompiler/Compiler/lib/libOpenModelicaCompiler.dylib');assert old_output in b['original_link_inputs'];report['original_file_inventory']=dict(bound_files=len(b['original_link_inputs']),actual_link_inputs=len(b['original_link_inputs'])-1,previous_link_output=old_output,all_unchanged=all(sha(Path(p))==h for p,h in b['original_link_inputs'].items()))
for variant in ['control','candidate']:
 links=[x for x in b['commands'] if x['log']==variant+'/link.log'];assert len(links)==1;argv=links[0]['argv'];local=[x for x in argv if str(B/variant/'objects') in x];assert {Path(x).name for x in local}=={'BackendDAEUtil.c.o','BackendDAEUtil_records.c.o','CodegenFMU.c.o','CodegenFMU_records.c.o'};report.setdefault('replacement_objects',{})[variant]={x:sha(Path(x)) for x in local}
for case in s['cases']:
 if not case['artifact_exists']:continue
 folder=R/'tests'/case['folder'];model=case['case']['model']
 if case['variant']=='candidate' and not case['case']['repeat']:
  other=next(x for x in s['cases'] if x['variant']=='control' and x['case']==case['case'])
  if case['case']['route']=='native':report['native_pair_identities']+=case['artifact_sha256']==other['artifact_sha256']
 if case['case']['route']!='native':
  with zipfile.ZipFile(folder/(model+'.fmu')) as z:
   names=[n for n in z.namelist() if Path(n).name in ['fmu2_model_interface.c','cvode_solver.c','cvode_solver.h'] and n.startswith('sources/')]
   assert len(names)==3,names
   for n in names:
    raw=z.read(n);normalized=raw.replace(('../'+model+'_FMU.h').encode(),b'../MODEL_FMU.h');h=digest(normalized);record=report['runtime_sources'].setdefault(n,dict(normalized_sha256=h,fmus=0,raw_sha256_by_case={}));assert record['normalized_sha256']==h;record['raw_sha256_by_case'][case['folder']]=digest(raw);record['fmus']+=1
for worker in s['workers']:
 if worker['variant']=='candidate' and worker['status']=='COMPLETED' and not worker['folder'].endswith('-repeat'):
  other=next((w for w in s['workers'] if w['folder']=='control/'+worker['folder'].split('/',1)[1]),None)
  if other and other['status']=='COMPLETED':report['fmi_pair_identities']+=worker['csv_sha256']==other['csv_sha256']
report['scope']='Paired incremental rebuild of two compiler modules and their record units, relinked against unchanged original objects/libraries; copied CLI prefixes with shared unchanged Frameworks. Not a fresh whole-compiler/application rebuild or GUI/release test.'
report['status']='PASS';(R/'source-audit.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS',report['native_pair_identities'],'native identities;',report['fmi_pair_identities'],'FMI identities;runtime source files',[(k,v['fmus']) for k,v in report['runtime_sources'].items()])
