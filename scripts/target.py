"""Shared platform build and frozen installer layout."""
import os
from pathlib import Path
import sys

if sys.platform == "win32":
    from windows import toolchain as native
elif sys.platform == "linux":
    from linux import toolchain as native
else:
    raise SystemExit(f"Unsupported platform: {sys.platform}")

FROZEN = getattr(sys, "frozen", False)
ROOT = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parents[1]
OUTPUT = ROOT / native.OUTPUT
TARGET = OUTPUT / "tools"
TOOLS = TARGET if FROZEN else Path(os.environ.get("SOS_TOOLS", TARGET)).resolve()
BIN = OUTPUT / "bin"
GAME = OUTPUT / "game"
CTR = TARGET / ("release/ctrx" + native.EXE)
RECOMP = TARGET / ("release/recomp" + native.EXE)
SETUP = ROOT / "build/package" / ("SOS-TOT-Setup" + native.EXE)


def configure_command(project, build, tools=TOOLS, generated=None, region="both"):
    cmd = native.configure(tools, OUTPUT, project) + [
        "-S", ROOT, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
        f"-DKEY_TOOLS={tools.as_posix()}", f"-DSOS_REGION={region}",
        "-DKEY_BUILD_HOST=" + ("OFF" if project == "module" else "ON"),
        "-DKEY_BUILD_MODULE=" + ("OFF" if project == "host" else "ON"),
    ]
    if generated:
        key = "KEY3DS_GENERATED_DIR" if region == "usa" else "SOS_JPN_GENERATED_DIR"
        cmd.append(f"-D{key}={generated.as_posix()}")
    return cmd


def check_tools(action):
    issue = native.tool_issue(action)
    if issue:
        details, command = issue
        raise SystemExit(f"Build requirements: {details}" + (f"\n{command}" if command else ""))
