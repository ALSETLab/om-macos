import hashlib,json,subprocess
from pathlib import Path
P=Path('/Users/USER/Developer/om-macos-discrete-output-20261112');S=Path('/Users/USER/Developer/om-macos-rebuild-20261102-01/source-gui-v1.27.2');R=Path(__file__).resolve().parent
pin='4f2b2b1d9475214ff7fdcf234133226e426c3fb9'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(S),*args])
assert git('rev-parse','HEAD').decode().strip()==pin
files={'OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo':[(1840,1875),(1903,1941),(8515,8526),(8557,8563)],'OMCompiler/Compiler/BackEnd/BackendVariable.mo':[(932,960),(1574,1587),(1600,1612)],'OMCompiler/Compiler/SimCode/SimCodeMain.mo':[(1428,1441)],'OMCompiler/Compiler/SimCode/SimCodeUtil.mo':[(15316,15338)],'OMCompiler/Compiler/Template/CodegenFMU.tpl':[(1280,1297)],'OMCompiler/Compiler/Template/CodegenFMU2.tpl':[(174,193)],'OMCompiler/Compiler/BackEnd/IndexReduction.mo':[(1322,1356)],'OMCompiler/SimulationRuntime/fmi/export/openmodelica/fmu2_model_interface.c':[(2186,2216)]}
report=dict(status='RUNNING',source_commit=pin,collector_sha256=sha(Path(__file__)),files=[])
for name,ranges in files.items():
 b=git('show',pin+':'+name);assert b==(S/name).read_bytes(),name;lines=b.decode().splitlines();report['files'].append(dict(source=name,sha256=sha(S/name),matches_pinned_git=True,excerpts={f'{a}-{z}':'\n'.join(f'{i+1}: {lines[i]}' for i in range(a-1,z)) for a,z in ranges}))
# Compare one-edit controls structurally, ignoring class-name differences.
base=(P/'models/discrete-output/ResetOutputStamp.mo').read_text()
comparisons={
'OutputStateStamp':base.replace('ResetOutputStamp','OutputStateStamp').replace('    reinit(x, -0.75);\n',''),
'ResetLocalStamp':base.replace('ResetOutputStamp','ResetLocalStamp').replace('discrete output Real','discrete Real'),
'ResetStateStamp':base.replace('ResetOutputStamp','ResetStateStamp').replace('  output Real x(', '  Real x(')}
for model,expected in comparisons.items():assert expected==(P/'models/discrete-output'/(model+'.mo')).read_text(),model
report['single_edit_controls']={m:sha(P/'models/discrete-output'/(m+'.mo')) for m in comparisons}
log=(R/'state-reduction/ResetOutputStamp-cs-default/compiler.log').read_text();repeat=(R/'state-reduction/ResetOutputStamp-cs-default-repeat/compiler.log').read_text();normalize=lambda s:s.replace(str(R/'state-reduction/ResetOutputStamp-cs-default-repeat'),'<CASE>').replace(str(R/'state-reduction/ResetOutputStamp-cs-default'),'<CASE>')
assert normalize(log)==normalize(repeat)
assert '  $y_der := 1.0;' in log and '$outputAlias_y ---d/dt---> $y_der' in log and 'IndexReduction.dynamicStateSelectionWork failed' in log
report['minimal_failure']=dict(model_sha256=sha(P/'models/discrete-output/ResetOutputStamp.mo'),log_sha256=sha(R/'state-reduction/ResetOutputStamp-cs-default/compiler.log'),repeat_normalized_log_identical=True,frontend='two equations and two variables; native and ME succeed',backend='CS trace differentiates sampled output alias and then fails dynamic state selection while attempting to solve the state derivative equation for the state.')
app=Path('/Users/USER/Developer/om-macos-release-build-20261108-01/final-preview/OpenModelica 1.27.2 Preview.app');compiler=app/'Contents/Resources/omc/lib/omc/libOpenModelicaCompiler.dylib';report['compiler_library_sha256']=sha(compiler)
report['interpretation']=['The frozen failure is an interaction among continuous-state output causality, reinit and the sampled discrete Real output in this two-variable fixture. Removing each feature separately restores CS export.','The pinned CS-only branch inserts Real-output derivatives without a discreteness guard; output aliases and dynamic-state-selection traces show how a sampled assignment enters derivative processing.','Removing the pass globally is insufficient: codegen maps every Real output to the internal derivative symbol for cs, so the four disabled-pass exports fail template generation.','A candidate repair must review both derivative introduction and generated reference mapping and preserve continuous-output derivative support. No patch or compiler rebuild is claimed.']
report['standard_reference']=dict(url='https://fmi-standard.org/assets/releases/FMI_for_ModelExchange_and_CoSimulation_v2.0.pdf',version='2.0, July25 2014',sections=['4.1, page97: output derivatives for continuous-time variables','4.2.1, page100: output-derivative API and maximum-order capability'],note='Used to frame the separate derivative-capability contract; no quotation or full specification is imported.')
report['status']='PASS';out=R/'source-review.json';assert not out.exists();out.write_text(json.dumps(report,indent=2)+'\n');print('PASS:8 pinned source files;3 single-edit controls;exact normalized failure repeat')
