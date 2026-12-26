"""Exercise the actual attachment check without a GitHub token or game files."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from release import pack
from target import OUTPUT, SETUP, native


class AttachmentTests(unittest.TestCase):
    def test_raw_download_and_digest(self):
        workflow = (ROOT / ".github/workflows/launcher.yml").read_text(encoding="utf-8")
        download, script = workflow.split("uses: actions/download-artifact@", 1)[1].split("python3 - <<'PY'", 1)
        self.assertIn("skip-decompress: true", download)
        self.assertIn("path: incoming", download)
        code = textwrap.dedent(script.split("\n          PY\n", 1)[0])
        runs = OUTPUT / "run"
        runs.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=runs) as tmp:
            work = Path(tmp)
            incoming = work / "incoming"
            incoming.mkdir()
            setup = work / SETUP.name
            setup.write_bytes(b"MZtest" if native.EXE else b"\x7fELFtest")
            archive = pack(setup, "734f3")
            data = archive.read_bytes()
            archive.unlink()
            env = dict(os.environ, ARCHIVE=archive.name, SHA256=hashlib.sha256(data).hexdigest(),
                       PLATFORM="windows" if native.EXE else "linux")
            for name in (archive.name, "artifact"):
                with self.subTest(name=name):
                    (incoming / name).write_bytes(data)
                    subprocess.run([sys.executable, "-c", code], cwd=work, env=env, check=True)
                    self.assertEqual(archive.read_bytes(), data)
                    archive.unlink()
            # A mistakenly extracted EXE must never be uploaded in place of the ZIP.
            (incoming / setup.name).write_bytes(setup.read_bytes())
            result = subprocess.run([sys.executable, "-c", code], cwd=work, env=env, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Archive digest mismatch", result.stderr)
            self.assertFalse(archive.exists())
