"""Read-only BB3E/BB3J CCI header checks. Exit 1 on mismatch, 2 on invalid input."""
import argparse
import hashlib
from pathlib import Path
from struct import unpack_from


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(path):
    with path.open("rb") as f:
        size = f.seek(0, 2)

        def read(offset, length):
            require(offset + length <= size, "read outside CCI")
            f.seek(offset)
            data = f.read(length)
            require(len(data) == length, "short read")
            return data

        header = read(0, 512)
        require(header[256:260] == b"NCSD", "expected NCSD")
        f.seek(0)
        print(size, hashlib.file_digest(f, "sha256").hexdigest())
        ok = True
        for index in (0, 1, 6, 7):
            start, count = unpack_from("<II", header, 0x120 + index * 8)
            if not count and index:
                continue
            base, length = start * 512, count * 512
            require(length >= 512 and base + length <= size, f"P{index} outside CCI")
            n = read(base, 512)
            require(n[256:260] == b"NCCH", f"P{index} missing NCCH")
            product = n[0x150:0x160].rstrip(b"\0")
            title = unpack_from("<Q", n, 0x118)[0]
            print(f"P{index} {base:#x}..{base+length:#x} {product!r} {title:016X}")
            require(n[0x18E] == 0, "expected 512-byte NCCH units")
            checks = []
            if not index:
                require((product, title) in {(b"CTR-P-BB3E", 0x000400000019F500),
                                             (b"CTR-P-BB3J", 0x0004000000185300)},
                        "expected BB3E USA or BB3J Japan")
                print("NoCrypto =", bool(n[0x18F] & 4))
                require(unpack_from("<I", n, 0x180)[0] == 1024, "unexpected ExHeader size")
                checks.append(("ExHeader", 512, 1024, 0x160))
            for name, field, digest in (("ExeFS", 0x1A0, 0x1C0), ("RomFS", 0x1B0, 0x1E0)):
                if index and name == "ExeFS":
                    continue
                pos, total, span = unpack_from("<III", n, field)
                require(pos and 0 < span <= total and (pos+total)*512 <= length,
                        f"P{index} invalid {name} range")
                checks.append((name, pos*512, span*512, digest))
            for name, pos, span, digest in checks:
                require(pos + span <= length, "range outside partition")
                data = read(base + pos, span)
                match = hashlib.sha256(data).digest() == n[digest:digest+32]
                print(f"  {name} {base+pos:#x} +{span:#x}", "OK" if match else "FAIL")
                if not index:
                    ok &= match
        return 0 if ok else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cci", type=Path)
    try:
        raise SystemExit(check(parser.parse_args().cci))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
