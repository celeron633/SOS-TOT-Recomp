"""Pack only the verified Windows setup. Never enumerate build/package."""
from hashlib import file_digest
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

from target import SETUP


def archive_name(revision=""):
    if revision and not re.fullmatch(r"[0-9a-f]{5}", revision):
        raise ValueError("Expected five hexadecimal commit characters")
    suffix = f"-{revision}" if revision else ""
    return f"SOS-TOT-Setup{suffix}-win64.zip"


def pack(setup: Path, revision=""):
    if setup.name != SETUP.name or setup.is_symlink() or not setup.is_file():
        raise ValueError("Missing or unexpected installer")
    with setup.open("rb") as stream:
        if stream.read(2) != b"MZ":
            raise ValueError("Expected Windows setup executable")
        stream.seek(0)
        digest = file_digest(stream, "sha256").digest()
    output = setup.with_name(archive_name(revision))
    with TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / output.name
        with ZipFile(archive, "w", ZIP_STORED) as z:
            z.write(setup, SETUP.name)
        with ZipFile(archive) as z:
            if z.namelist() != [SETUP.name]:
                raise ValueError("Unexpected release payload")
            with z.open(SETUP.name) as stream:
                if file_digest(stream, "sha256").digest() != digest:
                    raise ValueError("Installer changed during packaging")
        archive.replace(output)
    return output
