"""Build the native host, independent regional modules, or the standalone installer."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from bootstrap import install, prepare
from cartridge import cartridge
from package import package
from regions import CARTS, carts, inspect_rom
from target import BIN, CTR, GAME, OUTPUT, RECOMP, ROOT, TARGET, TOOLS, check_tools, configure_command, native


def run(*args, **kwargs):
    subprocess.run(args, cwd=ROOT, check=True, **kwargs)


def build_tools():
    check_tools("generate")
    cargo, env, mode = native.cargo(install, TOOLS)
    run(cargo, "build", "--release", mode, "--target-dir", TARGET, env=env)


def hashes(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).digest()
            for p in folder.iterdir() if p.suffix in (".c", ".h")}


def generate(region, path, verify=False):
    _, code_hash, folder = CARTS[region]
    dest = GAME / folder
    GAME.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=GAME) as tmp:
        extracted = Path(tmp) / "extracted"
        run(CTR, "--code-only", path, extracted)
        code = extracted / "code.bin"
        if not code.is_file() or hashlib.sha256(code.read_bytes()).hexdigest() != code_hash:
            raise SystemExit(f"Unsupported {region} program")
        generated = Path(tmp) / "out"
        run(RECOMP, "emit", extracted, generated)
        if dest.exists():
            if hashes(dest) != hashes(generated):
                raise SystemExit(f"Generated files differ. Preserved the existing directory: {dest}")
            print(f"Verified {region}: {dest}")
        elif verify:
            raise SystemExit(f"No baseline for {region}")
        else:
            generated.rename(dest)


def compile_target(project, region, jobs, test=False):
    prepare(*native.NATIVE, *(() if project == "module" else native.HOST))
    build = OUTPUT / (project if project == "host" else f"{project}-{region}")
    if project == "host":
        native.prepare_host(TOOLS, OUTPUT)
    cmd = configure_command(project, build, region=region)
    env = native.environment(TOOLS)
    run(*cmd, env=env)
    run(cmd[0], "--build", build, "-j", str(jobs), env=env)
    if test:
        run(Path(cmd[0]).with_name("ctest" + native.EXE), "--test-dir", build, "--output-on-failure", env=env)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="all",
                        choices=["all", "host", "module", "generate", "verify", "check", "installer", "release", "package"])
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--region", choices=["usa", "jpn", "both"])
    parser.add_argument("--rom", type=cartridge)
    args = parser.parse_args()
    action = args.action
    check_tools(action)
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if action in ("host", "installer", "release"):
        if args.rom or args.region:
            parser.error(f"{action} is built without cartridges or modules")
        if action in ("installer", "release"):
            run(sys.executable, ROOT / "tools/installer/freeze.py")
            if action == "release":
                from release import pack
                from target import SETUP
                revision = ""
                if os.environ.get("GITHUB_ACTIONS") == "true":
                    revision = subprocess.check_output(
                        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
                    ).strip()[:5]
                print(f"Public installer: {pack(SETUP, revision)}")
        else:
            compile_target("host", "both", args.jobs)
        return
    if args.rom:
        try:
            region = inspect_rom(args.rom)
        except ValueError as exc:
            parser.error(str(exc))
        if args.region and args.region != region:
            parser.error("--rom does not match --region")
        found = {region: args.rom}
    else:
        found = carts()
        region = args.region or "both"
    regions = list(CARTS) if region == "both" else [region]
    needed = [r for r in regions if args.rom or action in ("generate", "verify", "package")
              or not (GAME / CARTS[r][2] / "lookup.c").is_file()]
    for r in needed:
        if r not in found:
            parser.error(f"Missing {r} image. Use --rom FILE or --region to select one region.")
    if needed:
        build_tools()
        for r in needed:
            generate(r, found[r], action == "verify")
    if action in ("generate", "verify"):
        return
    if action != "module":
        compile_target("host", "both", args.jobs)
    compile_target("module", region, args.jobs, test=True)
    if action == "package":
        for r in regions:
            package(found[r], r)
    elif action == "all":
        default = found.get(regions[0])
        if default and (args.rom or args.region or not (BIN / "rom.path").exists()):
            try:
                path = os.path.relpath(default, BIN)
            except ValueError:
                path = str(default)
            (BIN / "rom.path").write_text(path, encoding="utf8")


if __name__ == "__main__":
    main()
