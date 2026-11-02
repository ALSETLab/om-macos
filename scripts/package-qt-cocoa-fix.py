"""Create an OMEdit app variant with the isolated, ABI-matched Cocoa fix."""
from pathlib import Path
import os
import hashlib,json,shutil,subprocess
root=Path(os.environ.get('OM_BUILD_ROOT', Path.home()/'Developer/om-macos-build'))
q=root/'qt-cocoa-6.12.0-fix01'
prefix=root/'install-gui-v1.27.2-apple-04'
original=prefix/'Applications/OMEdit.app'
app=prefix/'Applications/OMEdit-QtFix.app'
assert not app.exists()
plugin=q/'build03/plugins/platforms/libqcocoa.dylib'
assert plugin.is_file()
shutil.copytree(original,app,symlinks=True)
local_plugins=app/'Contents/PlugIns'
(local_plugins/'platforms').mkdir(parents=True)
shutil.copy2(plugin,local_plugins/'platforms/libqcocoa.dylib')
conf=f'''[Paths]
Prefix = /opt/homebrew
Documentation = share/qt/doc
Headers = include
Libraries = lib
LibraryExecutables = share/qt/libexec
Binaries = bin
Plugins = "{local_plugins}","/opt/homebrew/share/qt/plugins"
QmlImports = share/qt/qml
ArchData = share/qt
Data = share/qt
Translations = share/qt/translations
Examples = share/qt/examples
Tests = share/qt/tests
'''
(app/'Contents/Resources/qt.conf').write_text(conf)
for name in ['configure','build','configure02','build02','configure03','build03','dependencies']:
 f=Path('/private/tmp')/('om-qtfix-'+name+'.log')
 if f.exists():shutil.copy2(f,q/f.name)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
record={'status':'BUILT_AND_PACKAGED; GUI_VALIDATION_PENDING','app':str(app),'base_profile':'gui-v1.27.2-apple-04','qt_version':'6.12.0','qt_formula':'6.12.0_2','source_archive_sha256':sha(q/'downloads/qtbase-everywhere-src-6.12.0.tar.xz'),'upstream_fix_commit':'b74d6cb3c5e8418602494ae549b60839d88ef858','upstream_fix_patch_sha256':sha(q/'downloads/b74d6cb3c5e8418602494ae549b60839d88ef858.patch'),'plugin_sha256':sha(plugin),'homebrew_cocoa_sha256':sha(Path('/opt/homebrew/opt/qtbase/share/qt/plugins/platforms/libqcocoa.dylib')),'qt_conf':conf,'build_steps':47,'parallel_jobs':4,'added_dependencies':{'molten-vk':'1.4.2','vulkan-headers':'1.4.363.0'},'private_abi_requirement':'Rebuild or remove the local plugin before changing Homebrew qtbase version. It uses the installed Qt 6.12.0 private headers.','source':str(q),'build':'build03','initial_attempts':{'build':'Missing MoltenVK headers','build02':'Overstrict wrapper ASCII-cast flag removed'},'homebrew_backport_review':'Existing Homebrew backports modify md4c and forwarding headers, not Cocoa plugin source. Installed patched private headers are used.'}
(q/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
print(str(app))
