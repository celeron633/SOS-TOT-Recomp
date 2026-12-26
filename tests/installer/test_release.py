from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from release import archive_name, pack


class ReleaseTests(unittest.TestCase):
    def test_only_setup(self):
        runs = ROOT / "build/run"
        runs.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=runs) as tmp:
            setup = Path(tmp) / "SOS-TOT-Setup.exe"
            setup.write_bytes(b"MZtest")
            for name in ("game.cci", "save1.bin", "settings.json", "sos_tot_jpn.dll",
                         "SOS-TOT-USA-private-win64.zip"):
                setup.with_name(name).write_bytes(b"private")
            for rev in ("", "ab123"):
                archive = pack(setup, rev)
                self.assertEqual(archive.name, archive_name(rev))
                with ZipFile(archive) as z:
                    self.assertEqual(z.namelist(), [setup.name])
                    self.assertEqual(z.read(setup.name), b"MZtest")
                old = archive.read_bytes()
                setup.write_bytes(b"")
                with self.assertRaises(ValueError):
                    pack(setup, rev)
                self.assertEqual(old, archive.read_bytes())
                setup.write_bytes(b"MZtest")

    def test_revision(self):
        self.assertEqual(archive_name("a1b2c"), "SOS-TOT-Setup-a1b2c-win64.zip")
        for rev in ("abc", "../x", "main", "abcde\n", "12345/"):
            with self.assertRaises(ValueError):
                archive_name(rev)
