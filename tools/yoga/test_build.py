import importlib.util
import pathlib
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location('yoga_build', pathlib.Path(__file__).with_name('build.py'))
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class ArchiveSafety(unittest.TestCase):
    def test_reference_removes_tracking_and_keeps_local_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / 'index.html'
            helper = pathlib.Path(tmp) / 'skin_scripts.js'
            helper.write_text('mw.loader.state({});')
            p.write_text('<html><head><script src="https://www.googletagmanager.com/a.js"></script><script>window.dataLayer=[];gtag("config","test");</script><script src="../common/local.js"></script></head><body>C++ reference</body></html>')
            self.assertEqual(builder.sanitize_reference(tmp), 2)
            result = p.read_text()
            self.assertNotIn('googletagmanager', result)
            self.assertIn('../common/local.js', result)
            self.assertIn("connect-src 'none'", result)
            self.assertIn('C++ reference', result)
            self.assertIn('if (window.mw)', helper.read_text())
            builder.sanitize_reference(tmp)
            self.assertEqual(p.read_text(), result)

    def test_rejects_traversal_and_windows_drive_paths(self):
        for name in ['../outside.txt', '/outside.txt', 'C:/outside.txt', '..\\outside.txt']:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                with zipfile.ZipFile(root / 'input.zip', 'w') as z:
                    z.writestr(name, 'unexpected')
                with self.assertRaises(ValueError):
                    builder.extract(root / 'input.zip', root / 'output')
                self.assertFalse((root / 'outside.txt').exists())

    def test_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            with zipfile.ZipFile(root / 'input.zip', 'w') as z:
                info = zipfile.ZipInfo('link')
                info.external_attr = 0o120777 << 16
                z.writestr(info, '/outside')
            with self.assertRaises(ValueError):
                builder.extract(root / 'input.zip', root / 'output')

    def test_reference_paths_and_unicode_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            with zipfile.ZipFile(root / 'input.zip', 'w') as z:
                z.writestr('reference/en/a space.html', 'C++ reference')
            builder.extract(root / 'input.zip', root / 'output')
            self.assertEqual((root / 'output/reference/en/a space.html').read_text(), 'C++ reference')

    def test_valid_cached_download_does_not_need_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            f = root / 'cached'
            f.write_bytes(b'known bytes')
            result = builder.download(('cached', 'https://invalid.invalid', builder.sha(f)), root)
            self.assertEqual(result, f)


if __name__ == '__main__':
    unittest.main()
