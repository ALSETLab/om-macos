import hashlib,json,subprocess
from pathlib import Path
base=Path(__file__).parent;root=base/'diagnosis'
src=Path.home()/'Developer/om-macos-rebuild-20261102-01/source-gui-v1.27.2';third=src/'OMCompiler/3rdParty'
build=src.parent/'build-gui-v1.27.2-apple-04'
s=json.loads((root/'summary.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args])
head=git(src,'rev-parse','HEAD').decode().strip();pin=git(third,'rev-parse','HEAD').decode().strip()
assert head=='4f2b2b1d9475214ff7fdcf234133226e426c3fb9' and pin=='dfc66f9ee9ab081c79a33bcb208e3b307f48f16f'
assert pin in git(src,'ls-tree',head,'OMCompiler/3rdParty').decode()
report={'source_head':head,'third_party_gitlink':pin,'files':[],'archive_binding':{},'trace_link_lines':{},'native_binary_sha256':sha(root/'native/probe')}
selections=[(third,'sundials-5.4.0/src/cvode/cvode.c',[(137,144),(1104,1138),(1400,1427),(1489,1515),(1905,1926),(2423,2450)]),(src,'OMCompiler/SimulationRuntime/c/simulation/solver/cvode_solver.c',[(560,581)])]
for repo,name,ranges in selections:
 p=repo/name;revision=pin if repo==third else head;raw=git(repo,'show',revision+':'+name);assert p.read_bytes()==raw
 lines=raw.decode().splitlines()
 report['files'].append({'path':str(p.relative_to(src)),'git_repository':str(repo),'git_revision':revision,'sha256':sha(p),'matches_pinned_git_object':True,'excerpts':[{'first_line':a,'last_line':b,'text':'\n'.join(lines[a-1:b])} for a,b in ranges]})
for lib,h in s['native_libraries'].items():
 name=Path(lib).name;candidates=list((build/'OMCompiler/3rdParty/sundials-5.4.0').rglob(name));matches=[str(p) for p in candidates if sha(p)==h]
 report['archive_binding'][name]={'sha256':h,'original_build_matches':matches};assert len(matches)==1,(name,matches)
for v in ['boundary','internal']:
 ninja=root/v/'build/build.ninja';lines=[x.strip() for x in ninja.read_text().splitlines() if 'LINK_LIBRARIES =' in x]
 assert len(lines)==1 and 'libsundials_cvode.a' in lines[0]
 report['trace_link_lines'][v]={'build_ninja_sha256':sha(ninja),'link_line':lines[0]}
config=root/'boundary/unpacked/sources/sundials/sundials/sundials_config.h'
report['header']={'sha256':sha(config),'version_lines':[x for x in config.read_text().splitlines() if x.startswith('#define SUNDIALS_VERSION')]}
report['interpretation']='Pinned CVODE 5.4.0 advances the Nordsieck state with h but rounds tn += h in absolute time. Its stop-time and dense-output fuzz is 100*uround*(abs(tn)+abs(h or hu)); it can return the requested stop time by evaluating outside the final accepted step. The one-step scalar trace independently quantifies the mismatch. This is evidence for the pinned build, not a claim about current upstream releases.'
report['limits']='Archive identity binds packaged libraries to preserved Nov2 build artifacts; no new CVODE source rebuild occurred. Trace FMUs link the same cvode/nvecserial archives; standalone links only SUNDIALS static archives and libSystem.'
report['audit_correction']={'status':'CORRECTED_SOURCE_LOOKUP','initial_exit':128,'initial_command':['git','-C',str(src),'show',head+':OMCompiler/3rdParty/sundials-5.4.0/src/cvode/cvode.c'],'initial_stderr':"fatal: path 'OMCompiler/3rdParty/sundials-5.4.0/src/cvode/cvode.c' exists on disk, but not in '4f2b2b1d9475214ff7fdcf234133226e426c3fb9'",'receipt_note':'Recorded from tool output; initial script was inline and did not write a report. Correction resolves the declared third-party gitlink and reads its own pinned Git object. No simulation rerun or numerical change.'}
(base/'source-review.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'source_head':head,'third_party_pin':pin,'source_files_clean':len(report['files']),'original_build_archive_identities':len(report['archive_binding'])},indent=2))
