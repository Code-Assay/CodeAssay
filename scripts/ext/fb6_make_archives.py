#!/usr/bin/env python3
"""Write a built package as tar.gz or zip with one top folder, without owner names, extended attributes or system files.
Then read the archive back and compare every member with SHA256SUMS.

    make_archives.py <package folder> <top folder name in the archive> <archive.tar.gz | archive.zip>
"""
import gzip
import hashlib
import io
import sys
import tarfile
import zipfile
from pathlib import Path

pkg, top, arc = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
sums = {}
for line in (pkg / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    h, rel = line.split("  ", 1)
    sums[rel] = h
on_disk = sorted(p.relative_to(pkg).as_posix() for p in pkg.rglob("*") if p.is_file())
extra = [r for r in on_disk if r not in sums and r != "SHA256SUMS"]
if extra:
    sys.exit(f"files in the folder that SHA256SUMS does not list: {len(extra)}, first {extra[0]}")
names = sorted(sums) + ["SHA256SUMS"]
MTIME = 946684800  # 2000-01-01 00:00:00 UTC

if arc.name.endswith(".tar.gz"):
    with open(arc, "wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0) as gz, \
            tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for rel in names:
            data = (pkg / rel).read_bytes()
            ti = tarfile.TarInfo(f"{top}/{rel}")
            ti.size, ti.mtime, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname = len(data), MTIME, 0o644, 0, 0, "", ""
            tar.addfile(ti, io.BytesIO(data))
    seen, bad, owners, types = {}, [], set(), set()
    with tarfile.open(arc, "r:gz") as tar:
        for m in tar:
            types.add(m.type)
            owners.add((m.uid, m.gid, m.uname, m.gname))
            if m.pax_headers:
                bad.append(("pax header", m.name))
            seen[m.name] = hashlib.sha256(tar.extractfile(m).read()).hexdigest()
else:
    with zipfile.ZipFile(arc, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel in names:
            info = zipfile.ZipInfo(f"{top}/{rel}", date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (pkg / rel).read_bytes())
    seen, bad, owners, types = {}, [], set(), set()
    with zipfile.ZipFile(arc) as z:
        if z.comment:
            bad.append(("archive comment", ""))
        for info in z.infolist():
            if info.extra or info.comment:
                bad.append(("extra field or comment", info.filename))
            seen[info.filename] = hashlib.sha256(z.read(info)).hexdigest()

for name in seen:
    parts = name.split("/")
    if "__MACOSX" in parts or any(p.startswith("._") for p in parts) or ".DS_Store" in parts:
        bad.append(("system file", name))
want = {f"{top}/{rel}": h for rel, h in sums.items()}
differ = [n for n, h in want.items() if seen.get(n) != h]
not_listed = [n for n in seen if n not in want and n != f"{top}/SHA256SUMS"]
print(f"archive {arc.name}: {len(seen):,} members, {arc.stat().st_size:,} bytes")
print(f"members equal to SHA256SUMS: {len(want) - len(differ):,} of {len(want):,}; members not listed: {len(not_listed)}")
print(f"owner fields: {sorted(owners)}; member types: {sorted(types)}; problems: {bad[:5]} ({len(bad)})")
print(f"sha256 {hashlib.sha256(arc.read_bytes()).hexdigest()}")
sys.exit(1 if differ or not_listed or bad else 0)
