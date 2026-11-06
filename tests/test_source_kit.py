"""Exercise source-archive integrity failures without executing recovered content."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from source_kit import payload, verify


class SourceKitIntegrity(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.app = self.root/'App.app'; self.app.mkdir()
        (self.app/'runtime').write_bytes(b'local test payload')

    def archive(self, change=None):
        files = {'Candidate/CANDIDATE.json': json.dumps({'app_payload':payload(self.app)}).encode(),
                 'sources/input.c': b'/* source fixture */\n'}
        checks = ''.join(hashlib.sha256(data).hexdigest()+'  '+name+'\n' for name,data in files.items()).encode()
        files['SHA256SUMS'] = checks
        if change == 'tamper': files['sources/input.c'] += b'changed'
        if change == 'extra': files['undeclared'] = b'x'
        if change == 'traversal': files['../outside'] = b'x'
        if change == 'checksum_duplicate': files['SHA256SUMS'] += checks.splitlines(keepends=True)[0]
        result = self.root/'kit.tar.gz'
        with tarfile.open(result, 'w:gz') as tar:
            for name,data in files.items():
                entry = tarfile.TarInfo('kit/'+name); entry.size = len(data)
                tar.addfile(entry, io.BytesIO(data))
            if change == 'duplicate':
                entry = tarfile.TarInfo('kit/sources/input.c'); entry.size = 0; tar.addfile(entry, io.BytesIO())
            if change == 'symlink':
                entry = tarfile.TarInfo('kit/link'); entry.type = tarfile.SYMTYPE; entry.linkname = '/outside'; tar.addfile(entry)
        return result

    def test_valid_and_app_binding(self):
        self.assertEqual(verify(self.archive(), self.app)['status'], 'PASS')

    def test_modified_app_rejected(self):
        archive = self.archive(); (self.app/'runtime').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'app payload'): verify(archive, self.app)

    def test_corrupt_source_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Checksum mismatch'): verify(self.archive('tamper'))

    def test_undeclared_entry_rejected(self):
        with self.assertRaisesRegex(ValueError, 'file set'): verify(self.archive('extra'))

    def test_traversal_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Unsafe'): verify(self.archive('traversal'))

    def test_duplicate_entry_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate archive'): verify(self.archive('duplicate'))

    def test_symlink_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Nonregular'): verify(self.archive('symlink'))

    def test_duplicate_checksum_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate checksum'): verify(self.archive('checksum_duplicate'))


if __name__ == '__main__':
    unittest.main()
