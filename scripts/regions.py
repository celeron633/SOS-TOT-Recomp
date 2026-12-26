"""Supported base programs and known local cartridge images."""
import hashlib
from struct import unpack_from
from typing import NamedTuple
import re
from pathlib import Path
from target import ROOT

TITLES = {0x000400000019F500: "usa", 0x0004000000185300: "jpn"}
# Known cart fingerprint (tie-break only), required program hash, output folder.
CARTS = {
    "usa": ("10b27937f8df614fcc010f92fc1beeae309ee175225dff3f6e030f30ebdd3e43",
            "586e845436ee778270c87b66015c0004511ecee2f7976009e89e8fe3a9a69e21", "generated"),
    "jpn": ("87b0615c0789c875929aeabb35b55da98e5c4327503d972ad20767d3c7e80984",
            "28a01d04411407e49b404edaa5a18e0979c264c4392444ebe79fb70c64e36ed9", "generated-jpn"),
}


class Text(NamedTuple):
    en: str
    zh: str

    def __str__(self):
        return self.en


def inspect_rom(path: Path):
    if path.suffix.lower() not in (".cci", ".3ds") or not path.is_file():
        raise ValueError(Text("Choose a decrypted .cci or .3ds cartridge image.", "请选择已解密的 .cci 或 .3ds 卡带文件。"))
    with path.open("rb") as stream:
        header = stream.read(512)
        if len(header) != 512 or header[256:260] != b"NCSD":
            raise ValueError(Text("Missing NCSD header. Check the cartridge format.", "找不到 NCSD 卡带头，请检查文件格式。"))
        start, size = (x * 512 for x in unpack_from("<II", header, 0x120))
        if start < 512 or size < 0x600 or start + size > path.stat().st_size:
            raise ValueError(Text("The main partition is incomplete. Export the cartridge again.", "卡带主分区不完整，请重新导出镜像。"))
        stream.seek(start)
        data = stream.read(0x600)
        if data[0x100:0x104] != b"NCCH" or not data[0x18D] & 2:
            raise ValueError(Text("No executable NCCH partition was found.", "未找到可执行的 NCCH 主分区。"))
        # Some older dumpers leave NoCrypto unset. Verify actual plaintext too.
        plain = (unpack_from("<I", data, 0x180)[0] >= 0x400
                 and unpack_from("<I", data, 0x210)[0] == 0x100000
                 and data[0x400:0x408] == data[0x118:0x120])
        if not data[0x18F] & 4 and not plain:
            raise ValueError(Text("This cartridge is encrypted. Choose your decrypted dump.", "卡带仍处于加密状态，请使用自己导出的已解密镜像。"))
        unit = 512 << data[0x18E]

        def region(at):
            offset, length = (x * unit for x in unpack_from("<II", data, at))
            if offset < 0x600 or length < 512 or offset + length > size:
                raise ValueError(Text("ExeFS or RomFS extends beyond the partition. Check the dump.", "ExeFS 或 RomFS 分区越界，请检查镜像完整性。"))
            stream.seek(start + offset)
            return stream.read(512)

        exefs = region(0x1A0)
        entries = [exefs[i:i+8].rstrip(b"\0") for i in range(0, 160, 16) if exefs[i]]
        if (b".code" not in entries or region(0x1B0)[:4] != b"IVFC"
                or any(not re.fullmatch(rb"[.a-zA-Z0-9_-]+", name) or name in (b".", b"..") for name in entries)):
            raise ValueError(Text("ExeFS or RomFS is encrypted or damaged. Check the original cartridge.", "ExeFS 或 RomFS 未解密或已损坏，请检查原始卡带。"))
        title = unpack_from("<Q", data, 0x118)[0]
        if title not in TITLES:
            raise ValueError(Text(f"Unsupported Title ID {title:016X}. Select BB3E or BB3J.", f"不支持此镜像（{title:016X}），请选择美版 BB3E 或日版 BB3J。"))
        if not plain:
            raise ValueError(Text("The extended header is encrypted or damaged. Export the cartridge again.", "扩展头未解密或已损坏，请重新导出镜像。"))

        return TITLES[title]


def carts():
    found = {}
    for path in sorted((ROOT / "rom").glob("*")):
        if path.suffix.lower() not in (".3ds", ".cci") or not path.is_file():
            continue
        try:
            region = inspect_rom(path)
        except (ValueError, OSError):
            continue
        if region not in found:
            found[region] = path
        else:
            with path.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() == CARTS[region][0]:
                    found[region] = path
    return found
