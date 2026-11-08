#!/usr/bin/env python3
"""Map every deployed image/archive to recorded sources and notices.

Preserve provider SBOM limitations; a source-tree notice superset does not prove
Chromium link coverage or determine combined-work licensing.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
from source_kit import sha


def text_sha(path):
    """Compare machine code independent of relocation/load-command/signature edits."""
    with path.open('rb') as f:
        header=f.read(32)
        if header[:4]!=bytes.fromhex('cffaedfe'):return None
        ncmds=struct.unpack_from('<I',header,16)[0]
        for _ in range(ncmds):
            begin=f.tell();cmd,size=struct.unpack('<II',f.read(8));data=f.read(size-8)
            if cmd==0x19:
                nsects=struct.unpack_from('<I',data,56)[0]
                for n in range(nsects):
                    section=data[64+n*80:64+(n+1)*80]
                    if section[:16].split(b'\0')[0] in [b'__text', b'__const']:
                        length,offset=struct.unpack_from('<QI',section,40)
                        f.seek(offset);digest=hashlib.sha256()
                        while length:
                            block=f.read(min(length,1024*1024))
                            if not block:raise ValueError('Truncated Mach-O')
                            digest.update(block);length-=len(block)
                        return digest.hexdigest()
            f.seek(begin+size)
    return None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['app','base','sources','notices','root','cocoa-manifest']:
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();root=a.root.resolve();app=a.app.resolve();base=a.base.resolve()
    if root.exists() or any(root.is_relative_to(x.resolve()) for x in [a.app,a.base,a.sources,a.notices,Path(__file__).parents[1]]):p.error('Use a fresh external root')
    root.mkdir(parents=True)
    source=json.loads((a.sources/'summary.json').read_text())
    notices=json.loads((a.notices/'summary.json').read_text())['notices']
    formulae=json.loads((app/'Contents/Resources/Notices/bundled-homebrew-formulae.json').read_text())
    by_name=defaultdict(list)
    for formula in formulae:
        prefix=(Path('/opt/homebrew/opt')/formula['name']).resolve()
        for f in prefix.rglob('*'):
            if f.is_file():by_name[f.name].append((formula['name'],f.resolve()))
        sboms=prefix/'share/qt/sbom'
        if sboms.is_dir():shutil.copytree(sboms,root/'provider-sboms'/formula['name'])
    local=defaultdict(list)
    search=[base/'build-gui-v1.27.2-apple-04',base/'fmi-repair-rebuild-01',base/'cs-repair-20261101-01/install-modelica-fmi']
    for folder in search:
        for f in folder.rglob('*'):
            if f.is_file() and not f.is_symlink() and (f.suffix in ['.a','.dylib'] or f.name in ['omc','omc-diff','OMSimulator','OMEdit','modelica-fmi']):local[f.name].append(f)
    records=[];unmapped=[]
    for f in sorted(app.rglob('*')):
        if not f.is_file() or f.is_symlink():continue
        with f.open('rb') as stream:magic=stream.read(8)
        if magic[:4]!=bytes.fromhex('cffaedfe') and magic!=b'!<arch>\n':continue
        record={'path':str(f.relative_to(app)),'sha256':sha(f),'kind':'archive' if magic==b'!<arch>\n' else 'Mach-O'}
        digest=text_sha(f) if record['kind']=='Mach-O' else record['sha256']
        record['text_sha256']=digest if record['kind']=='Mach-O' else None
        name='OMEdit' if f.name=='OMEdit.bin' else ('gmake' if record['path']=='Contents/Resources/omc/bin/make' else f.name)
        matches=[]
        if record['path'] in ['Contents/MacOS/OMEdit','Contents/MacOS/omc','Contents/MacOS/configure-profile']:
            record.update(provider='ALSETLab',sources=['native/om-launch.c','native/configure-profile.cpp'],notices=['LICENSE','LICENSE-SCOPE.md'])
        elif f.name=='libqcocoa.dylib':
            manifest=json.loads(a.cocoa_manifest.read_text())
            if text_sha(Path(manifest['plugin']))!=digest:raise ValueError('Cocoa code does not match build input')
            record.update(provider='qtbase+two-local-patches',sources=['homebrew/qtbase','patches/qt-6.12.0-accessibility-lifetime.patch','patches/qt-6.12.0-accessibility-destroy-event.patch'],notices=[n['notice'] for n in notices if n['notice'].startswith('homebrew/qtbase/')])
        else:
            for formula,candidate in by_name.get(name,[]):
                if text_sha(candidate)==digest and digest is not None:matches.append((formula,candidate))
            if matches:
                provider=matches[0][0]
                record.update(provider=provider,installed_inputs=[str(x[1]) for x in matches],
                    sources=[{k:i[k] for k in ['formula','url','sha256']} for i in source['inputs'] if i['formula']==provider],
                    notices=[n['notice'] for n in notices if n['notice'].startswith('homebrew/'+provider+'/')])
            else:
                for candidate in local.get(name,[]):
                    d=sha(candidate) if record['kind']=='archive' else text_sha(candidate)
                    if d==digest:matches.append(candidate)
                if matches:
                    provider='Modelica-FMI' if any('cs-repair-' in str(x) for x in matches) else 'OpenModelica'
                    record.update(provider=provider,local_inputs=[str(x.relative_to(base)) for x in matches],
                        sources=['sources/Modelica-FMI','sources/Cargo.lock','sources/rust-crates'] if provider=='Modelica-FMI' else ['sources/OpenModelica','sources/repaired-OMSimulator','sources/repaired-FMI-runtime'],
                        notices=[n['notice'] for n in notices if n['notice'].startswith(('Modelica-FMI/','rust/') if provider=='Modelica-FMI' else ('OpenModelica/','repaired-OMSimulator/','repaired-FMI-runtime/'))])
                else:
                    record.update(provider='UNRESOLVED',sources=[],notices=[]);unmapped.append(record['path'])
        records.append(record)
    # Record actual compiler link statements, including static dependencies.
    build=base/'build-gui-v1.27.2-apple-04/build.ninja'
    text=build.read_text();links=[]
    for block in re.split(r'(?=^build )',text,flags=re.M):
        if not block.startswith('build '):continue
        first=block.splitlines()[0]
        if not re.search(r': (?:C|CXX)_(?:SHARED_LIBRARY|EXECUTABLE|STATIC_LIBRARY)_LINKER',first):continue
        target=first.split(': ',1)[0][6:]
        libraries=re.search(r'^  LINK_LIBRARIES = (.*)$',block,re.M)
        links.append({'target':target,'archive_inputs':sorted(set(re.findall(r'[^\s|]+\.a(?=\s|$)',first+(libraries.group(1) if libraries else '')))),
            'object_count':len(re.findall(r'\.o(?=\s|$)',first))})
    (root/'compiler-link-graph.json').write_text(json.dumps({'input_sha256':sha(build),'links':links},indent=2)+'\n')
    packages=[];warnings=[]
    for sbom in sorted((root/'provider-sboms').rglob('*.spdx')):
        data=sbom.read_text()
        if 'not listing all of its consumed 3rd party dependencies' in data:warnings.append(str(sbom.relative_to(root)))
        for block in re.split(r'(?=^PackageName: )',data,flags=re.M)[1:]:
            def field(key):
                m=re.search('^'+re.escape(key)+r': (.*)$',block,re.M);return m.group(1) if m else None
            packages.append({'document':str(sbom.relative_to(root)),'name':field('PackageName'),'id':field('SPDXID'),
                'license_declared':field('PackageLicenseDeclared'),'license_concluded_by_provider':field('PackageLicenseConcluded'),
                'coverage_warning':'not listing all of its consumed 3rd party dependencies' in block,
                'relationships':re.findall(r'^Relationship: (.*)$',block,re.M)})
    (root/'qt-provider-packages.json').write_text(json.dumps(packages,indent=2)+'\n')
    # Deduplicate large notice sets; every row references a retained collection.
    groups={}
    for record in records:
        key=record['provider'];group=groups.setdefault(key,{'sources':record['sources'],'notices':record['notices']})
        record.pop('sources');record.pop('notices');record['evidence_group']=key
    (root/'components.json').write_text(json.dumps({'components':records,'evidence_groups':groups},indent=2)+'\n')
    result={'status':'MAPPED_WITH_DECLARED_GAPS' if not unmapped else 'INCOMPLETE_MAPPING',
        'images':sum(r['kind']=='Mach-O' for r in records),'static_archives':sum(r['kind']=='archive' for r in records),
        'unmapped':unmapped,'qt_provider_packages':len(packages),'provider_incomplete_sboms':warnings,
        'source_inputs':len(source['inputs']),'collected_notices':len(notices),'compiler_link_records':len(links),
        'remaining':['Provider Qt WebEngine SBOM explicitly omits third-party dependencies: conservative Chromium notices/source retained; exact GN link coverage not established',
                     'Installed Qt WebEngine formula also references Patches/node/icu4c-79.patch outside recorded Homebrew SBOM',
                     'License alternatives, static-link combined-work obligations, codecs and release terms require explicit resolution',
                     'Full Qt-from-source reconstruction and hardened Developer ID replacement are not established by binary inventory'],
        'scope':__doc__}
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
