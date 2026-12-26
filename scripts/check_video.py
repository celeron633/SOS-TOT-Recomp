"""Exercise real MOFLEX playback in a new, isolated test directory on Windows."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile

from target import BIN, ROOT
from regions import CARTS, carts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("region", choices=CARTS)
    parser.add_argument("--press-a", action="store_true", help="test leaving the video with A")
    args = parser.parse_args()
    rom = carts().get(args.region)
    if not rom:
        parser.error("Supported cartridge missing")
    runs = ROOT / "build/run/video"
    runs.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix=args.region + "-", dir=runs))
    print(out, flush=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("KEY3DS_")}
    spec = "920:240:4" if args.press_a else "920:360:19"
    env.update(SDL_AUDIO_DRIVER="dummy", KEY3DS_HIDDEN="1", KEY3DS_HOME=str(out / "data"),
               KEY3DS_STATE_DIR=str(out / "data/state"), KEY3DS_FPS="1",
               KEY3DS_WINDOW_SCREENSHOT=f"view:{spec}")
    if args.press_a:
        env["KEY3DS_PRESS"] = "a@1000"
    log = out / "log.txt"
    with log.open("wb") as stream:
        subprocess.run([BIN / "SOS-TOT.exe", rom], cwd=out, env=env, check=True,
                       timeout=170, stdout=stream, stderr=subprocess.STDOUT)
    report = log.read_text(encoding="utf8", errors="replace")
    finish = re.search(r"y2r: finalized after (\d+) conversions", report)
    if not finish or int(finish[1]) < 30:
        raise SystemExit("No completed movie session")
    count = int(finish[1])
    if (args.press_a and count >= 4544) or (not args.press_a and count != 4544):
        raise SystemExit(f"Unexpected conversion count for this playback mode: {count}")
    shots = list(out.glob("view*.png"))
    if len(shots) != int(spec.split(":")[-1]) or len({hashlib.sha256(p.read_bytes()).digest() for p in shots}) < 3:
        raise SystemExit("Missing or static video captures")
    print(f"{finish[0]}. Check the screenshots for video and title transitions.")


if __name__ == "__main__":
    main()
