"""Build publication-readiness artifacts with a normalized source archive."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import os
import subprocess
import sys
import tarfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", type=Path, required=True)
    parser.add_argument("--epoch", type=int, default=1760000000)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [sys.executable, "-m", "build", "--outdir", str(args.outdir)],
        check=True,
        env={**os.environ, "SOURCE_DATE_EPOCH": str(args.epoch)},
    )
    archives = list(args.outdir.glob("*.tar.gz"))
    if len(archives) != 1:
        raise RuntimeError("expected exactly one source archive")
    normalize_sdist(archives[0], args.epoch)
    for artifact in sorted(args.outdir.iterdir()):
        if artifact.is_file():
            print(f"{artifact.name}  {sha256(artifact)}")
    return 0


def normalize_sdist(path: Path, epoch: int) -> None:
    """Normalize gzip and tar metadata without changing archive contents."""

    with tarfile.open(path, "r:gz") as source:
        members = []
        for member in source.getmembers():
            data = source.extractfile(member).read() if member.isfile() else None
            member.mtime = epoch
            member.uid = 0
            member.gid = 0
            member.uname = ""
            member.gname = ""
            member.pax_headers = {}
            members.append((member, data))

    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=epoch) as zipped:
            with tarfile.open(
                fileobj=zipped, mode="w", format=tarfile.PAX_FORMAT
            ) as target:
                for member, data in members:
                    target.addfile(member, None if data is None else _BytesReader(data))
    temporary.replace(path)


class _BytesReader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.position = 0

    def read(self, size: int = -1) -> bytes:
        if size < 0:
            size = len(self.data) - self.position
        start = self.position
        self.position += size
        return self.data[start : start + size]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


if __name__ == "__main__":
    raise SystemExit(main())
