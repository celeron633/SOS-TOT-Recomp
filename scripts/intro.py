"""Use the game's no-movie path on startup. Only transform the local build copy."""
from pathlib import Path
import sys

region, source, output = sys.argv[1:]
start, getter, end = {
    "usa": ("00180948: bl 0x4c229c", "00180954: bl 0x4c237c", "00180958: ldr r1"),
    "jpn": ("00180818: bl 0x4bfe48", "00180824: bl 0x4bff28", "00180828: ldr r1"),
}[region]
text = Path(source).read_text(encoding="utf8")
markers = ["    /* " + k for k in (start, getter, end)]
if any(text.count(k) != 1 for k in markers):
    raise ValueError(f"Unexpected {region} startup code")
a, b, c = map(text.index, markers)
if not a < b < c or c - a > 1024:
    raise ValueError("Unexpected opening scene layout")
# Do not construct a player. Both following states already handle a null player.
Path(output).write_text(text[:a] + "    ctx->r[0] = 0;\n" + text[c:], encoding="utf8")
