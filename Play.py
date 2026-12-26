"""Run a verified local cartridge without changing the other region's settings."""
import argparse
import subprocess

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from target import BIN
from regions import CARTS, carts, inspect_rom
from cartridge import cartridge


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("region", choices=CARTS, nargs="?")
    parser.add_argument("--rom", type=cartridge)
    args = parser.parse_args()
    region = args.region or "usa"
    exe = BIN / "SOS-TOT.exe"
    if not exe.exists():
        parser.error("Run python scripts/build.py first.")
    if args.rom:
        try:
            region = inspect_rom(args.rom)
        except ValueError as e:
            parser.error(str(e))
        if args.region and args.region != region:
            parser.error("Cartridge does not match the selected region")
    rom = args.rom or carts().get(region)
    if not rom:
        parser.error(f"No matching {region} cartridge in rom/.")
    if not (BIN / "modules" / f"sos_tot_{region}.dll").exists():
        parser.error(f"Build the module with python scripts/build.py --region {region}")
    return subprocess.call([exe, rom], cwd=BIN)


if __name__ == "__main__":
    raise SystemExit(main())
