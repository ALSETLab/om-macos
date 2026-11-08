#!/usr/bin/env python3
"""Read the bundled Chromium attribution page using an isolated Qt test helper."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
from source_kit import sha

p=argparse.ArgumentParser(description=__doc__)
for name in ['app','helper','root']:p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args();root=a.root.resolve();app=a.app.resolve()
if root.exists() or root.is_relative_to(app):p.error('Fresh external root required')
root.mkdir(parents=True)
exe=root/'webengine-credits';shutil.copy2(a.helper,exe)
project=Path(__file__).resolve().parents[1]
runpy.run_path(str(project/'scripts/run-qt-accessibility-probe.py'))['relocate'](exe,app/'Contents/Frameworks')
web=app/'Contents/Frameworks/QtWebEngineCore.framework/Versions/A'
env=dict(os.environ,HOME=str(root/'home'),QT_PLUGIN_PATH=str(app/'Contents/PlugIns'),
 QT_QPA_PLATFORM_PLUGIN_PATH=str(app/'Contents/PlugIns/platforms'),
 QTWEBENGINEPROCESS_PATH=str(web/'Helpers/QtWebEngineProcess.app/Contents/MacOS/QtWebEngineProcess'),
 QTWEBENGINE_RESOURCES_PATH=str(web/'Resources'),QTWEBENGINE_LOCALES_PATH=str(web/'Resources/qtwebengine_locales'),
 DYLD_PRINT_LIBRARIES='1')
(root/'home').mkdir()
# Reject inherited global sandbox overrides for this source/notice check.
for key in ['QTWEBENGINE_DISABLE_SANDBOX','QTWEBENGINE_CHROMIUM_FLAGS']:env.pop(key,None)
with (root/'run.log').open('w') as log:
 result=subprocess.run([str(exe),str(root/'credits.html')],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=45)
log=(root/'run.log').read_text()
qt=[line.rsplit('> ',1)[-1] for line in log.splitlines() if 'dyld[' in line and re.search(r'/Qt\w+\.framework/',line)]
valid=bool(qt) and all(x.startswith(str(app/'Contents/Frameworks')+'/') for x in qt)
report={'status':'PASS' if result.returncode==0 and valid else 'FAIL','exit':result.returncode,
 'single_bundled_qt_runtime':valid,'renderer_sandbox_override':False,
 'engine_sha256':sha(web/'QtWebEngineCore'),'credits_sha256':sha(root/'credits.html') if (root/'credits.html').exists() else None,
 'scope':'Attribution resource supplied by the deployed engine; not independent GN link graph reconstruction'}
(root/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
raise SystemExit(0 if report['status']=='PASS' else 1)
