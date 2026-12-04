#!/usr/bin/env python3
"""
Task 0 (Mục 11): Đọc sources.csv, gọi lệnh ffmpeg cắt đúng 20 frame (4s, 5fps, rộng 1280px)
cho từng clip trong raw/ và ghép lưới 5x4 làm contact sheet bằng Pillow.

Cách chạy:
  python3 code/cut_and_contact_sheet.py --sources sources.csv --raw-dir raw --team teamA
"""
import argparse
import csv
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def load_font(size: int = 14):
    for fp in ["/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]:
        if Path(fp).exists():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_grid_5x4(frame_dir: Path, out_jpg: Path, header_text: str):
    imgs = sorted(frame_dir.glob("*.jpg"))[:20]
    if not imgs:
        return
    tw, th, hh = 320, 180, 36
    canvas = Image.new("RGB", (5 * tw, hh + 4 * th), (20, 28, 44))
    draw = ImageDraw.Draw(canvas)
    draw.text((10, 8), header_text, fill=(255, 255, 255), font=load_font(15))
    f_tag = load_font(12)
    for idx, p in enumerate(imgs):
        r, c = divmod(idx, 5)
        im = Image.open(p).convert("RGB").resize((tw, th))
        d = ImageDraw.Draw(im)
        d.rectangle([4, 4, 96, 23], fill=(0, 0, 0))
        d.text((8, 6), f"f{idx+1:02d} ({idx*0.2:.1f}s)", fill=(255, 230, 80), font=f_tag)
        canvas.paste(im, (c * tw, hh + r * th))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--raw-dir", default="raw")
    ap.add_argument("--frames-dir", default="frames")
    ap.add_argument("--team", default="teamA")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    args = ap.parse_args()

    with open(args.sources, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for r in rows:
        cid = r["clip_id"].strip()
        vpath = Path(args.raw_dir) / r["video_file"].strip()
        fdir = Path(args.frames_dir) / cid
        fdir.mkdir(parents=True, exist_ok=True)
        if vpath.exists():
            cmd = [
                args.ffmpeg, "-y",
                "-ss", r["start_time"].strip(),
                "-i", str(vpath),
                "-vf", "fps=5,scale=1280:-2",
                "-frames:v", "20",
                "-q:v", "2",
                str(fdir / f"{args.team}_{cid}_%03d.jpg"),
            ]
            subprocess.run(cmd, check=True)
        build_grid_5x4(
            fdir,
            Path("contact_sheets") / f"{cid}_sheet.jpg",
            f"{cid} | {r['location']} | {r['scene']} ({r['conditions']}) | {r['licence_or_consent']}",
        )
        print(f"[OK] {cid}: {len(list(fdir.glob('*.jpg')))} frames")


if __name__ == "__main__":
    main()
