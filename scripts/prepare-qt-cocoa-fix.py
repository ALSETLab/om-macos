"""Prepare an isolated Cocoa-plugin build against the installed Qt 6.12.0 ABI."""
from pathlib import Path
import os
import hashlib, subprocess, tarfile, shutil
root = Path(os.environ.get('OM_BUILD_ROOT', Path.home()/'Developer/om-macos-build'))/'qt-cocoa-6.12.0-fix01'
archive = root/'downloads/qtbase-everywhere-src-6.12.0.tar.xz'
expected = 'a951bd163c7b80fc6b8c88d7668fb56abf91c152373e13c10666763238131307'
assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected
src = root/'qtbase-everywhere-src-6.12.0'
assert not src.exists()
with tarfile.open(archive) as t: t.extractall(root, filter='data')
patch=root/'downloads/b74d6cb3c5e8418602494ae549b60839d88ef858.patch'
assert hashlib.sha256(patch.read_bytes()).hexdigest() == 'e0158ec9584d0577896ae9112670c3d8212a71c34bf5b3e40969df4a0b424f24'
subprocess.run(['git','apply','--check',str(patch)],cwd=src,check=True)
subprocess.run(['git','apply',str(patch)],cwd=src,check=True)
plugin=src/'src/plugins/platforms/cocoa'
shutil.copy2(plugin/'CMakeLists.txt',root/'CMakeLists.upstream.txt')
# Retain upstream source/resource/feature lists via small CMake adapters.
wrapper=(Path(__file__).resolve().parent/'qt-cocoa-CMakeLists.txt').read_text()
(root/'CMakeLists.txt').write_text(wrapper)
print('Verified official Qt archive; applied reviewed upstream fix; prepared isolated plugin build.')
