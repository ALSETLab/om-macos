from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
PROJECT=Path('/Users/USER/Developer/om-macos-full-build-20261115')
OUT=PROJECT/'results/discrete-output-full-build-20261115'
OUT.mkdir(exist_ok=False)
def digest(b):return hashlib.sha256(b).hexdigest()
selected=set(p for p in ROOT.iterdir() if p.is_file() and p.suffix in ['.json','.log','.txt','.patch','.py'])
selected.update(p for p in (ROOT/'logs').rglob('*') if p.is_file())
for directory in ['test-cli-v1.27.2-apple-03','test-msl-cli-v1.27.2-apple-03']:
 selected.update(p for p in (ROOT/directory).iterdir() if p.is_file() and p.suffix in ['.csv','.mo','.mos'])
for p in (ROOT/'focused').rglob('*'):
 if not p.is_file():continue
 rel=p.relative_to(ROOT/'focused')
 if 'unpacked' in rel.parts or 'CMakeFiles' in rel.parts:continue
 if p.suffix in ['.mo','.mos','.csv'] or p.name in ['compiler.log','worker.log','result.json','summary.json'] or 'generated' in rel.parts:selected.add(p)
for directory in ['regression','regression-02','regression-cs-03']:
 for p in (ROOT/directory).rglob('*'):
  if not p.is_file():continue
  rel=p.relative_to(ROOT/directory)
  if any(s in rel.parts for s in ['unpacked','Resources','CMakeFiles']):continue
  if p.name.endswith(('_info.json','_external_functions.json')):continue
  if p.suffix in ['.mo','.mos','.csv','.log','.patch','.json'] or p.name in ['linkage.txt','ImportedStageA.mo.original','ImportedStageB.mo.original']:selected.add(p)
records=[]
for p in sorted(selected):
 rel=p.relative_to(ROOT);raw=p.read_bytes();data=raw;transforms=[]
 if p.suffix!='.csv':
  s=raw.decode()
  if p.suffix=='.log':
   lines=s.splitlines(keepends=True)
   kept=[line for line in lines if not line.startswith('dyld[') or any(k in line for k in ['libOpenModelicaCompiler.dylib','libModelicaFMI.dylib','/om-macos-full-build-run-20261115-01/'])]
   if kept!=lines:transforms.append('omit unrelated dyld diagnostic lines; retain compiler/runtime/FMU loads and all non-dyld output')
   s=''.join(kept)
  normalized=s.replace('/Users/USER','/Users/USER')
  if normalized!=s:transforms.append('personal home path normalization')
  data=normalized.encode()
 dest=OUT/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 records.append(dict(source=str(rel),destination=str(rel),original_sha256=digest(raw),imported_sha256=digest(data),csv_bytes_unchanged=p.suffix=='.csv' and data==raw,transformations=transforms))
manifest=dict(raw_root=str(ROOT).replace('/Users/USER','/Users/USER'),files_count=len(records),csv_count=sum(x['csv_bytes_unchanged'] for x in records),files=records,scope='Full numerical CSV bytes, reports, executed models/scripts, generated focused FMU source/metadata and build/test logs. Normalized paths; unrelated dyld lines omitted explicitly. Source/build/install caches and compiled artifacts remain external.')
(OUT/'import-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Imported',manifest['files_count'],'files and',manifest['csv_count'],'unchanged CSVs; bytes',sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()))
