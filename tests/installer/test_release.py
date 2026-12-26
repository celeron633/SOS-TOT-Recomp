from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from release import archive_name, pack
from package import package
from target import OUTPUT, SETUP, native


class ReleaseTests(unittest.TestCase):
    def test_only_setup(self):
        runs = OUTPUT / "run"
        runs.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=runs) as tmp:
            setup = Path(tmp) / SETUP.name
            payload = b"MZtest" if native.EXE else b"\x7fELFtest"
            setup.write_bytes(payload)
            for name in ("game.cci", "save1.bin", "settings.json", "sos_tot_jpn.dll", "sos_tot_jpn.so",
                         "SOS-TOT-USA-private-win64.zip"):
                setup.with_name(name).write_bytes(b"private")
            for rev in ("", "ab123"):
                archive = pack(setup, rev)
                self.assertEqual(archive.name, archive_name(rev))
                if native.EXE:
                    with ZipFile(archive) as z:
                        self.assertEqual(z.namelist(), [setup.name])
                        self.assertEqual(z.read(setup.name), payload)
                else:
                    with tarfile.open(archive, "r:gz") as tar:
                        member, = tar.getmembers()
                        self.assertEqual(member.name, setup.name)
                        self.assertEqual(member.mode, 0o755)
                        self.assertEqual(tar.extractfile(member).read(), payload)
                old = archive.read_bytes()
                setup.write_bytes(b"")
                with self.assertRaises(ValueError):
                    pack(setup, rev)
                self.assertEqual(old, archive.read_bytes())
                setup.write_bytes(payload)

    def test_private_archive_uses_one_region(self):
        runs = OUTPUT / "run"
        runs.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=runs) as tmp:
            root = Path(tmp)
            exe = root / native.APP
            exe.write_bytes(b"host")
            exe.chmod(0o755)
            (root / "modules").mkdir()
            for region in ("usa", "jpn"):
                (root / native.module(region)).write_bytes(region.encode())
            rom = root / "sample.3ds"
            rom.write_bytes(b"synthetic")
            (root / "save0.bin").write_bytes(b"private")
            with patch("package.OUTPUT", root), patch("package.BIN", root), \
                    patch("package.runtime_files", return_value={native.APP: exe}):
                package(rom, "jpn")
            archive, = (root / "package").iterdir()
            expected = {f"SOS-TOT-JPN/{name}" for name in (native.APP, native.module("jpn"), "game.3ds")}
            if native.EXE:
                with ZipFile(archive) as z:
                    self.assertEqual(set(z.namelist()), expected)
            else:
                with tarfile.open(archive, "r:gz") as tar:
                    self.assertEqual(set(tar.getnames()), expected)
                    self.assertTrue(tar.getmember(f"SOS-TOT-JPN/{native.APP}").mode & 0o111)

    def test_revision(self):
        suffix = "win64.zip" if native.EXE else "linux-x86_64.tar.gz"
        self.assertEqual(archive_name("a1b2c"), "SOS-TOT-Setup-a1b2c-" + suffix)
        for rev in ("abc", "../x", "main", "abcde\n", "12345/"):
            with self.assertRaises(ValueError):
                archive_name(rev)
