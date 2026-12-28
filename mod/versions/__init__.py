"""One file per version of the game, found by themselves: add a version by
adding a file. Each sets PRODUCT (the game file's product code) and the
places that differ per version."""

import importlib
import pkgutil


def product(path):
    """The product code in a .3ds file, e.g. CTR-P-BPJP."""
    with open(path, "rb") as f:
        f.seek(0x120)
        f.seek(int.from_bytes(f.read(4), "little") * 0x200 + 0x150)
        return f.read(16).rstrip(b"\0").decode("ascii", "replace")


def of(path):
    """The version of this game file, or None: another game, or a version
    without a file here."""
    code = product(path)
    for info in pkgutil.iter_modules(__path__):
        version = importlib.import_module(__name__ + "." + info.name)
        if version.PRODUCT == code:
            return version
    return None
