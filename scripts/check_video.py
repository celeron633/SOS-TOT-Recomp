"""Exercise real MOFLEX playback in a new, isolated test directory."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from target import BIN, OUTPUT, native
from regions import CARTS, carts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("region", choices=CARTS)
    parser.add_argument("--press-a", action="store_true", help="test leaving the video with A")
    args = parser.parse_args()
    rom = carts().get(args.region)
    if not rom:
        parser.error("Supported cartridge missing")
    runs = OUTPUT / "run/video"
    runs.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix=args.region + "-", dir=runs))
    print(out, flush=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("KEY3DS_")}
    env.update(SDL_AUDIO_DRIVER="dummy", KEY3DS_HIDDEN="1", KEY3DS_HOME=str(out / "data"),
               KEY3DS_STATE_DIR=str(out / "data/state"), KEY3DS_FPS="1", KEY3DS_CONTROL=str(out))
    log = out / "log.txt"
    commands = out / "cmd"

    def send(lines):
        with commands.open("a", encoding="ascii", newline="\n") as f:
            f.write(lines + "\n")

    with log.open("wb") as stream, subprocess.Popen(
            [BIN / native.APP, rom], cwd=out, env=env, stdout=stream, stderr=subprocess.STDOUT) as process:
        def wait_for(marker, seconds):
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise SystemExit(f"Replay exited early, see {log}")
                match = re.search(marker, log.read_bytes())
                if match:
                    return match
                time.sleep(0.25)
            raise SystemExit(f"Timeout waiting for {marker!r}, see {log}")

        try:
            # Software Vulkan may spend many VBlanks compiling shaders before playback.
            wait_for(rb"y2r: first conversion", 90)
            send("wait 50\nshot opening\nwait 90\nshot movie")
            if args.press_a:
                send("hold a 10")
            finish = wait_for(rb"y2r: finalized after (\d+) conversions", 240)
            send("wait 240\nshot title\nlog title-captured")
            wait_for(rb"control: +title-captured", 45)
        finally:
            if process.poll() is None:
                process.terminate()

    count = int(finish[1])
    if (args.press_a and not 30 <= count < 4544) or (not args.press_a and count != 4544):
        raise SystemExit(f"Unexpected conversion count for this playback mode: {count}")
    shots = [out / f"{name}.png" for name in ("opening", "movie", "title")]
    if any(not p.is_file() for p in shots) or len({hashlib.sha256(p.read_bytes()).digest() for p in shots}) != 3:
        raise SystemExit(f"Missing or static video captures, see {out}")
    print(f"Y2R: {count} conversions. Check the screenshots for video and title transitions.")


if __name__ == "__main__":
    main()
