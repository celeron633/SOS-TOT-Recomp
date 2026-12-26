"""Allowlisted runtime assets and private per-region ZIPs."""
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
from target import BIN, ROOT, OUTPUT, native


def runtime_files():
    files = {name: BIN / name for name in (
        native.APP, "LICENSE", "IMGUI-LICENSE.txt", "JSON-LICENSE.txt", "THIRD-PARTY.txt",
    )}
    files.update(native.runtime_files(ROOT, BIN))
    return files


def package(rom, region):
    name = f"SOS-TOT-{region.upper()}"
    output = OUTPUT / "package" / f"{name}-private-win64.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    files = runtime_files()
    files[native.module(region)] = BIN / native.module(region)
    files["game" + rom.suffix.lower()] = rom
    with TemporaryDirectory(dir=output.parent) as tmp:
        from pathlib import Path
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=1) as z:
            for file, path in files.items():
                if not path.stat().st_size:
                    raise ValueError(f"Empty file: {path}")
                z.write(path, f"{name}/{file}")
        with ZipFile(archive) as z:
            if z.testzip() or set(z.namelist()) != {f"{name}/{f}" for f in files}:
                raise ValueError("Invalid private archive")
        archive.replace(output)
    print(f"Private ZIP including cartridge and module: {output}")
