#!/usr/bin/env python3
"""Kiểm tra quy cách dữ liệu QCD-25 & QCD-27 cho Lab Ngày 20."""
import csv
import hashlib
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
REQUIRED_COLS = [
    "clip_id", "video_file", "source_type", "url_or_owner",
    "licence_or_consent", "recorded_date", "location",
    "start_time", "scene", "conditions", "overlap", "note",
]

errors = []
src_csv = BASE / "sources.csv"
if not src_csv.exists():
    errors.append("QCD-25: Thiếu file sources.csv")
else:
    with open(src_csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 10:
        errors.append(f"QCD-25: sources.csv có {len(rows)} dòng (cần 10)")
    for r in rows:
        for c in REQUIRED_COLS:
            if c not in r:
                errors.append(f"QCD-25: Thiếu cột {c}")
        if not r.get("url_or_owner") or not r.get("licence_or_consent"):
            errors.append(f"QCD-25: {r.get('clip_id')} thiếu nguồn hoặc giấy phép")

for i in range(1, 11):
    cid = f"c{i:02d}"
    fdir = BASE / "frames" / cid
    imgs = sorted(fdir.glob("*.jpg"))
    if len(imgs) != 20:
        errors.append(f"QCD-27: {cid} có {len(imgs)} frame (cần đúng 20)")
        continue
    hashes = set()
    for idx, p in enumerate(imgs, 1):
        expected = f"teamA_{cid}_{idx:03d}.jpg"
        if p.name != expected:
            errors.append(f"QCD-27: Sai tên/thứ tự {p.name} != {expected}")
        w, h = Image.open(p).size
        if w != 1280:
            errors.append(f"QCD-27: {p.name} rộng {w}px (cần 1280px)")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if digest in hashes:
            errors.append(f"QCD-27: Frame trùng mã băm tại {p.name}")
        hashes.add(digest)

if errors:
    print("PHÁT HIỆN LỖI:")
    for e in errors:
        print(" -", e)
    raise SystemExit(1)
print("PASS QCD-25 & QCD-27: Đủ 10 clip x 20 frame = 200 frame (1280px), đúng tên/thứ tự, 0 frame trùng, sources.csv hợp lệ!")
