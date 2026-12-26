"""Allowlisted runtime assets and private per-region archives."""
from pathlib import Path
import tarfile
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
    suffix = "win64.zip" if native.EXE else "linux-x86_64.tar.gz"
    output = OUTPUT / "package" / f"{name}-private-{suffix}"
    output.parent.mkdir(parents=True, exist_ok=True)
    files = runtime_files()
    files[native.module(region)] = BIN / native.module(region)
    files["game" + rom.suffix.lower()] = rom
    with TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / output.name
        for path in files.values():
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(f"Missing or empty file: {path}")
        if native.EXE:
            with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=1) as z:
                for file, path in files.items():
                    z.write(path, f"{name}/{file}")
            with ZipFile(archive) as z:
                if z.testzip() or set(z.namelist()) != {f"{name}/{f}" for f in files}:
                    raise ValueError("Invalid private archive")
        else:
            with tarfile.open(archive, "w:gz", compresslevel=1, dereference=True) as tar:
                for file, path in files.items():
                    tar.add(path, arcname=f"{name}/{file}", recursive=False)
            with tarfile.open(archive, "r:gz") as tar:
                if set(tar.getnames()) != {f"{name}/{f}" for f in files}:
                    raise ValueError("Invalid private archive")
                if not tar.getmember(f"{name}/{native.APP}").mode & 0o111:
                    raise ValueError("Missing executable permission")
        archive.replace(output)
    print(f"Private archive including cartridge and module: {output}")
