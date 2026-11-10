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
 name=Path(lib).name;installed=src.parent/'install-gui-v1.27.2-apple-04/lib/omc'/name
 assert sha(installed)==h
 candidates=list((build/'OMCompiler/3rdParty/sundials-5.4.0').rglob(name));assert len(candidates)==1
 original=candidates[0]
 def members(path):
  names=subprocess.check_output(['/usr/bin/ar','-t',str(path)],text=True).splitlines()
  return {n:hashlib.sha256(subprocess.check_output(['/usr/bin/ar','-p',str(path),n])).hexdigest() for n in names if not n.startswith('__.SYMDEF')}
 package_members=members(Path(lib));original_members=members(original);assert package_members==original_members
 report['archive_binding'][name]={'sha256':h,'original_install':str(installed),'original_install_exact':True,'original_build':str(original),'original_build_archive_sha256':sha(original),'original_build_member_hashes':package_members,'original_build_members_exact':True,'note':'Compare object members separately: ar archive container metadata/index bytes are not necessarily identical after install.'}
for v in ['boundary','internal']:
 ninja=root/v/'build/build.ninja';lines=[x.strip() for x in ninja.read_text().splitlines() if 'LINK_LIBRARIES =' in x]
 assert len(lines)==1 and 'libsundials_cvode.a' in lines[0]
 report['trace_link_lines'][v]={'build_ninja_sha256':sha(ninja),'link_line':lines[0]}
config=root/'boundary/unpacked/sources/sundials/sundials/sundials_config.h'
report['header']={'sha256':sha(config),'version_lines':[x for x in config.read_text().splitlines() if x.startswith('#define SUNDIALS_VERSION')]}
report['interpretation']='Pinned CVODE 5.4.0 advances the Nordsieck state with h but rounds tn += h in absolute time. Its stop-time and dense-output fuzz is 100*uround*(abs(tn)+abs(h or hu)); it can return the requested stop time by evaluating outside the final accepted step. The one-step scalar trace independently quantifies the mismatch. This is evidence for the pinned build, not a claim about current upstream releases.'
report['limits']='Archive identity binds packaged libraries to the preserved Nov2 installation, and object-member identity binds them to the original build archives; no new CVODE source rebuild occurred. Trace FMUs link the same cvode/nvecserial archives; standalone links only SUNDIALS static archives and libSystem.'
report['audit_correction']={'status':'CORRECTED_SOURCE_LOOKUP','initial_exit':128,'initial_command':['git','-C',str(src),'show',head+':OMCompiler/3rdParty/sundials-5.4.0/src/cvode/cvode.c'],'initial_stderr':"fatal: path 'OMCompiler/3rdParty/sundials-5.4.0/src/cvode/cvode.c' exists on disk, but not in '4f2b2b1d9475214ff7fdcf234133226e426c3fb9'",'receipt_note':'Recorded from tool output; initial script was inline and did not write a report. Correction resolves the declared third-party gitlink and reads its own pinned Git object. No simulation rerun or numerical change.'}
report['archive_audit_correction']={'initial_assertion':'Expected whole build-archive hash to match packaged archive; no matches for libsundials_cvode.a','initial_script':'review-source-attempt01.py','initial_script_sha256':sha(base/'review-source-attempt01.py'),'correction':'Require exact original installed-archive hash and independently compare every non-index object member to the original build archive. Preserve differing archive-container hashes.'}
(base/'source-review.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'source_head':head,'third_party_pin':pin,'source_files_clean':len(report['files']),'original_build_archive_identities':len(report['archive_binding'])},indent=2))
