"""Builds the owner's tarball. Same source, same bytes."""
import gzip
import io
import tarfile
from pathlib import Path

from . import VERSION

RUN = """#!/bin/sh
# Opens the desk (for the subject) and the control room (for you). Needs Python 3.10 or newer, nothing else.
cd "$(dirname "$0")" && exec python3 -m underfloor "$@"
"""


def build(out):
    here, top = Path(__file__).parent, f"underfloor-{VERSION}"
    files = {f"{top}/run": RUN.encode(), f"{top}/README.md": (here / "README.md").read_bytes()}
    for p in sorted(here.rglob("*")):
        if p.is_file() and p.suffix in (".py", ".html", ".md", ".txt"):
            files[f"{top}/underfloor/{p.relative_to(here).as_posix()}"] = p.read_bytes()
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size, info.mode = len(data), 0o755 if name.endswith("/run") else 0o644
            tar.addfile(info, io.BytesIO(data))
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{top}.tar.gz"
    with open(path, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as z:
        z.write(raw.getvalue())
    return path
