#!/usr/bin/env python3
"""Rebuild two compiler modules in paired isolated prefixes; reuse bound original link inputs."""
import argparse,difflib,hashlib,json,os,re,shlex,shutil,subprocess
from pathlib import Path
PROJECT=Path(__file__).resolve().parents[1]
MODULES=['BackendDAEUtil','CodegenFMU']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def require(v,m):
    if not v:raise ValueError(m)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['root','source','build','app']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();source=a.source.resolve();build=a.build.resolve();app=a.app.resolve();compiler=build/'OMCompiler/Compiler';oldprefix=app/'Contents/Resources/omc'
    require(not root.exists() and 'Dropbox' not in root.parts and not root.is_relative_to(PROJECT),'Fresh external root required');root.mkdir(parents=True)
    require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()=='4f2b2b1d9475214ff7fdcf234133226e426c3fb9','Wrong source pin')
    protected=[oldprefix/'bin/omc',oldprefix/'lib/omc/libOpenModelicaFMIRuntimeC.a',app/'Contents/MacOS/OMEdit',app/'Contents/MacOS/OMEdit.bin',*[app/'Contents/Resources/libraries/FMI/Resources/Library/darwin64'/n for n in ['modelica-fmi','libModelicaFMI.dylib']],oldprefix/'lib/omc/libOpenModelicaCompiler.dylib']
    report=dict(status='RUNNING',script_sha256=sha(Path(__file__)),spec_sha256=sha(PROJECT/'research/DISCRETE-OUTPUT-REPAIR.json'),commands=[],protected_before={str(x):sha(x) for x in protected},variants={},original_link_inputs={},source_files={})
    env=dict(os.environ,DEVELOPER_DIR='/Applications/Xcode.app/Contents/Developer',CCACHE_DISABLE='1',PYTHONDONTWRITEBYTECODE='1')
    def execute(argv,cwd,log,timeout=300,extra=None):
        print(str(log.relative_to(root)),flush=True)
        with log.open('w') as f:
            result=subprocess.run(list(map(str,argv)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env=dict(env,**(extra or {})),timeout=timeout)
        report['commands'].append(dict(argv=list(map(str,argv)),cwd=str(cwd),log=str(log.relative_to(root)),exit=result.returncode,sha256=sha(log)));save(root/'summary.json',report);require(result.returncode==0,'Command failed: '+str(log));return log.read_text()
    try:
        ninja=(build/'build.ninja').read_text();report['build_ninja_sha256']=sha(build/'build.ninja');bomc=compiler/'boot/bootstrapped/bin/bomc';report['bootstrap_sha256']=sha(bomc)
        # Read commands without invoking Ninja's build graph or post-build mutations.
        commands=subprocess.check_output(['/opt/homebrew/bin/ninja','-t','commands','OMCompiler/Compiler/lib/libOpenModelicaCompiler.dylib'],cwd=build,text=True).splitlines()
        linkline=next(x for x in reversed(commands) if '-dynamiclib' in x and '-o OMCompiler/Compiler/lib/libOpenModelicaCompiler.dylib' in x);(root/'original-link-command.txt').write_text(linkline+'\n');tokens=shlex.split(linkline);start=tokens.index('/usr/bin/clang++');end=tokens.index('&&',start) if '&&' in tokens[start:] else len(tokens);link=tokens[start:end];require('-dynamiclib' in link,'Link command not recognized')
        for value in link:
            f=Path(value) if value.startswith('/') else build/value
            if not value.startswith('-') and f.is_file() and f.suffix in ['.o','.a','.dylib','.tbd']:report['original_link_inputs'][str(f)]=sha(f)
        require(len(report['original_link_inputs'])>800,'Incomplete original link input binding')
        interfaces=root/'interfaces';interfaces.mkdir()
        for pattern in ['*.interface.mo','*.depends','*.public.imports']:
            for f in compiler.glob(pattern):shutil.copy2(f,interfaces/f.name)
        report['interfaces']={p.name:sha(p) for p in interfaces.iterdir()}
        for variant in ['control','candidate']:
            folder=root/variant;folder.mkdir();src=folder/'source';src.mkdir();template=src/'Template';template.mkdir();cfiles=folder/'c_files';cfiles.mkdir();objects=folder/'objects';objects.mkdir()
            names=subprocess.check_output(['git','ls-files','OMCompiler/Compiler/Template'],cwd=source,text=True).splitlines()
            for name in names:
                rel=Path(name).relative_to('OMCompiler/Compiler/Template');dest=template/rel;dest.parent.mkdir(parents=True,exist_ok=True);data=subprocess.check_output(['git','show','HEAD:'+name],cwd=source);dest.write_bytes(data)
            backend='OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo';(src/'BackendDAEUtil.mo').write_bytes(subprocess.check_output(['git','show','HEAD:'+backend],cwd=source))
            report['source_files'][variant]={str(f.relative_to(src)):sha(f) for f in src.rglob('*') if f.is_file()}
            if variant=='candidate':
                f=src/'BackendDAEUtil.mo';text=f.read_text();old='if BackendVariable.isOutputVar(var) and BackendVariable.isRealVar(var) then';require(text.count(old)==1,'Ambiguous backend anchor');f.write_text(text.replace(old,'if BackendVariable.isOutputVar(var) and BackendVariable.isRealVar(var) and not BackendVariable.isVarDiscrete(var) then'))
                f=template/'CodegenFMU.tpl';text=f.read_text();start=text.index('template mapRealOutputDerivatives(');end=text.index('end mapRealOutputDerivatives;',start);part=text[start:end];old='case SIMVAR(name=name, type_=T_REAL()) then';require(part.count(old)==1,'Ambiguous template anchor');f.write_text(text[:start]+part.replace(old,'case SIMVAR(name=name, type_=T_REAL(), isDiscrete=false) then')+text[end:])
            execute([bomc,'-d=failtrace',template/'CodegenFMU.tpl'],template,folder/'template.log')
            for module in MODULES:
                script=(compiler/(module+'.compile.mos')).read_text();script=script.replace(str(compiler),str(interfaces));script=script.replace(str(source/'OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo'),str(src/'BackendDAEUtil.mo')).replace(str(source/'OMCompiler/Compiler/Template/CodegenFMU.mo'),str(template/'CodegenFMU.mo'));script=script.replace(str(interfaces/'c_files'),str(cfiles));mos=folder/(module+'.compile.mos');mos.write_text(script)
                execute([bomc,'-g=MetaModelica','-n=1',mos],folder,folder/(module+'-generate.log'))
                for stem in [module,module+'_records']:
                    key='OMCompiler/Compiler/CMakeFiles/OpenModelicaCompiler.dir/c_files/'+stem+'.c.o';match=re.search(r'^build '+re.escape(key)+r':[^\n]*\n((?:  [^\n]*\n)+)',ninja,re.M);require(match is not None,'Compile stanza missing');fields=dict(line.strip().split(' = ',1) for line in match.group(1).splitlines() if ' = ' in line)
                    argv=['/usr/bin/clang',*shlex.split(fields['DEFINES']),*shlex.split(fields['FLAGS']),*shlex.split(fields['INCLUDES']),'-iquote',str(compiler/'c_files'),'-o',objects/(stem+'.c.o'),'-c',cfiles/(stem+'.c')]
                    execute(argv,folder,folder/(stem+'-compile.log'))
            prefix=folder/'Contents/Resources/omc';prefix.parent.mkdir(parents=True);execute(['/bin/cp','-cR',oldprefix,prefix],folder,folder/'copy-prefix.log');(folder/'Contents/Frameworks').symlink_to(app/'Contents/Frameworks',target_is_directory=True)
            output=prefix/'lib/omc/libOpenModelicaCompiler.dylib';rebuilt=folder/'libOpenModelicaCompiler-unadjusted.dylib';argv=[]
            for i,value in enumerate(link):
                if i==link.index('-o')+1:argv.append(str(rebuilt));continue
                if value.startswith('-Wl,-rpath,'):continue
                f=Path(value) if value.startswith('/') else build/value
                if value.endswith('.c.o') and Path(value).stem in [m+'.c' for m in MODULES]+[m+'_records.c' for m in MODULES]:argv.append(str(objects/Path(value).name))
                elif not value.startswith('-') and f.is_file():argv.append(str(f))
                else:argv.append(value)
            argv+=['-Wl,-rpath,@loader_path'];execute(argv,build,folder/'link.log');shutil.copy2(rebuilt,output)
            changes=['/usr/bin/install_name_tool','-id','@loader_path/libOpenModelicaCompiler.dylib','-change','@rpath/libOpenModelicaRuntimeC.dylib','@loader_path/libOpenModelicaRuntimeC.dylib','-change','@rpath/libomcgc.dylib','@loader_path/libomcgc.dylib','-change','/opt/homebrew/opt/gettext/lib/libintl.8.dylib','@loader_path/../../../../Frameworks/libintl.8.dylib',output]
            execute(changes,folder,folder/'relocate.log');execute(['/usr/bin/codesign','--force','--sign','-',output],folder,folder/'adhoc-library.log');execute(['/usr/bin/otool','-L',output],folder,folder/'linkage.log')
            execute([prefix/'bin/omc','--version'],folder,folder/'loaded-version.log',extra={'OPENMODELICAHOME':str(prefix),'DYLD_PRINT_LIBRARIES':'1'})
            require(str(output) in (folder/'loaded-version.log').read_text(),'Rebuilt compiler was not loaded')
            report['variants'][variant]=dict(prefix=str(prefix),compiler_sha256=sha(output),unadjusted_sha256=sha(rebuilt),source_after={str(f.relative_to(src)):sha(f) for f in src.rglob('*') if f.is_file()},generated={f.name:sha(f) for f in cfiles.iterdir() if f.is_file()},objects={f.name:sha(f) for f in objects.iterdir() if f.is_file()});save(root/'summary.json',report)
        for module in MODULES:
            require((root/'control/c_files'/(module+'.h')).read_bytes()==(root/'candidate/c_files'/(module+'.h')).read_bytes(),'Module interface changed')
        patch=''
        for relative,name in [('BackendDAEUtil.mo','OMCompiler/Compiler/BackEnd/BackendDAEUtil.mo'),('Template/CodegenFMU.tpl','OMCompiler/Compiler/Template/CodegenFMU.tpl'),('Template/CodegenFMU.mo','OMCompiler/Compiler/Template/CodegenFMU.mo')]:
            before=(root/'control/source'/relative).read_text().splitlines(True);after=(root/'candidate/source'/relative).read_text().splitlines(True);patch+=''.join(difflib.unified_diff(before,after,fromfile='a/'+name,tofile='b/'+name))
        (root/'discrete-output-candidate.patch').write_text(patch)
        require(all(sha(Path(p))==h for p,h in report['original_link_inputs'].items()),'Original build input changed');require(sha(bomc)==report['bootstrap_sha256'],'Bootstrap changed')
        report.update(status='BUILT_PAIRED_MODULES',module_headers_identical=True,original_link_inputs_unchanged=True,patch_sha256=sha(root/'discrete-output-candidate.patch'))
    except Exception as e:report.update(status='FAIL',exception=repr(e));raise
    finally:
        report['protected_after']={str(x):sha(x) for x in protected};report['protected_unchanged']=report['protected_before']==report['protected_after'];save(root/'summary.json',report)
    print(json.dumps({k:report[k] for k in ['status','module_headers_identical','original_link_inputs_unchanged','protected_unchanged']},indent=2))
if __name__=='__main__':main()
