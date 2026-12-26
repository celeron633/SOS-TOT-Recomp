"""Opt-in end-to-end check with two local dumps. Uses temporary installations under the platform build tree."""
from pathlib import Path
import sys
import tempfile
import subprocess
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "tools/installer"),str(root / "scripts")]
from pipeline import inspect_rom, setup, native
from regions import carts
from target import OUTPUT

def main():
    runs = OUTPUT / "run"
    runs.mkdir(exist_ok=True, parents=True)
    images = carts()
    for region in ("usa","jpn"):
        other = "jpn" if region == "usa" else "usa"
        with tempfile.TemporaryDirectory(dir=runs, prefix="安装测试 ") as tmp:
            out = Path(tmp)
            marker = out / "data/settings.json"
            marker.parent.mkdir()
            marker.write_text("{}")
            def log(line):
                if not line.startswith("["):
                    print(line,flush=True)
            setup(images[region], out, lambda *_:None, log)
            assert inspect_rom(next(out.glob("game.*"))) == region
            assert (out / native.module(region)).is_file()
            assert not (out / native.module(other)).exists()
            assert marker.read_text() == "{}"
            subprocess.run([out / native.APP, "--help"], check=True)
            try:
                setup(images[other], out, lambda *_:None, log)
            except ValueError as exc:
                assert "separate folders" in str(exc)
            else:
                raise AssertionError("Region overwrite")
            print(region,"OK",flush=True)
if __name__ == "__main__":
    main()
