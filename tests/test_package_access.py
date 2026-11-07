"""Regression for the owner-only OpenIPSL/OMSimulator package-copy failure."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from package_access import audit, normalize, require_access
from source_kit import payload


class PackageAccess(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.original = self.root/'original.app'; self.original.mkdir(mode=0o755)
        library = self.original/'OpenIPSL'; library.mkdir(mode=0o700)
        (library/'package.mo').write_text('package OpenIPSL end OpenIPSL;\n')
        (library/'package.mo').chmod(0o600)
        launcher = self.original/'OMSimulatorPython3'; launcher.write_text('#!/usr/bin/python3\n')
        launcher.chmod(0o700)

    def test_private_source_rejected_and_copy_repaired_without_byte_change(self):
        before = payload(self.original)
        self.assertEqual(audit(self.original)['status'],'FAIL')
        copy = self.root/'new.app'; shutil.copytree(self.original,copy)
        changes = normalize(copy)
        self.assertEqual(len(changes),3)
        self.assertEqual(require_access(copy)['status'],'PASS')
        self.assertEqual(payload(copy),before)
        self.assertEqual(payload(self.original),before)
        self.assertEqual((self.original/'OpenIPSL').stat().st_mode & 0o777,0o700)
        self.assertEqual((copy/'OMSimulatorPython3').stat().st_mode & 0o777,0o755)
        self.assertEqual((copy/'OpenIPSL/package.mo').stat().st_mode & 0o777,0o644)

    def test_owner_execute_only_is_rejected(self):
        normalize(self.original)
        (self.original/'OMSimulatorPython3').chmod(0o744)
        self.assertEqual(audit(self.original)['status'],'FAIL')

    def test_external_symlink_is_not_modified_and_is_rejected(self):
        normalize(self.original)
        outside=self.root/'outside';outside.write_text('private');outside.chmod(0o600)
        (self.original/'link').symlink_to(outside)
        normalize(self.original)
        self.assertEqual(outside.stat().st_mode & 0o777,0o600)
        self.assertEqual(audit(self.original)['status'],'FAIL')

    def test_copy_gate_rejects_missing_resource(self):
        normalize(self.original)
        reference={'app_payload':payload(self.original),'access':require_access(self.original)}
        record=self.root/'copy.json';record.write_text(json.dumps(reference))
        copy=self.root/'partial.app';shutil.copytree(self.original,copy)
        (copy/'OpenIPSL/package.mo').unlink()
        proc=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve().parents[1]/'scripts/audit-package-access.py'),
            '--app',str(copy),'--expected-payload',str(record)],capture_output=True,text=True)
        self.assertEqual(proc.returncode,1)
        self.assertFalse(json.loads(proc.stdout)['payload_match'])


if __name__ == '__main__':unittest.main()
