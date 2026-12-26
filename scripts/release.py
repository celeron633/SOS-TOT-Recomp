"""Publish only verified setup executables. Never enumerate build/package."""
from hashlib import file_digest
from pathlib import Path
import re
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from target import SETUP, native


def archive_name(revision=""):
    if revision and not re.fullmatch(r"[0-9a-f]{5}", revision):
        raise ValueError("Expected five hexadecimal commit characters")
    suffix = f"-{revision}" if revision else ""
    platform = "win64.zip" if native.EXE else "linux-x86_64.tar.gz"
    return f"SOS-TOT-Setup{suffix}-{platform}"


def _tar(source, archive):
    with tarfile.open(archive, "w:gz", compresslevel=1) as tar:
        info = tar.gettarinfo(str(source), arcname=source.name)
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        info.mode = 0o755
        with source.open("rb") as stream:
            tar.addfile(info, stream)
    with tarfile.open(archive, "r:gz") as tar:
        info, = tar.getmembers()
        if info.name != source.name or not info.isfile() or info.mode != 0o755:
            raise ValueError("Unexpected Linux release payload")
        with tar.extractfile(info) as stream:
            return file_digest(stream, "sha256").digest()


def _zip(source, archive):
    with ZipFile(archive, "w", ZIP_STORED) as z:
        z.write(source, source.name)
    with ZipFile(archive) as z:
        if z.namelist() != [source.name]:
            raise ValueError("Unexpected Windows release payload")
        with z.open(source.name) as stream:
            return file_digest(stream, "sha256").digest()


def pack(setup: Path, revision=""):
    if setup.name != SETUP.name or setup.is_symlink() or not setup.is_file():
        raise ValueError("Missing or unexpected installer")
    magic = b"MZ" if native.EXE else b"\x7fELF"
    with setup.open("rb") as stream:
        if stream.read(len(magic)) != magic:
            raise ValueError(f"Expected {native.LABEL} setup executable")
        stream.seek(0)
        digest = file_digest(stream, "sha256").digest()
    output = setup.with_name(archive_name(revision))
    with TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / output.name
        actual = _zip(setup, archive) if native.EXE else _tar(setup, archive)
        if actual != digest:
            raise ValueError("Installer changed during packaging")
        archive.replace(output)
    return output
