import sys

if sys.platform == "linux":
    from .linux import shell
else:
    from .windows import shell
