#!/usr/bin/env python3
"""
Cut 10-second road dashcam clips (5 fps, 1280px wide, H.264, no audio),
extract 20 keyframes per clip (2 fps across 10s), and generate 5x4 contact sheets.
"""
import csv
import json
import os
import subprocess
import sys
from pathlib import Path

SCRATCH_PYDEPS = "/Users/macintoshhd/.gemini/antigravity/brain/dbc942ce-3cb9-4d5e-aacc-de06d881c835/scratch/pydeps"
if os.path.isdir(SCRATCH_PYDEPS) and SCRATCH_PYDEPS not in sys.path:
    sys.path.insert(0, SCRATCH_PYDEPS)

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import imageio_ffmpeg
    FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG_BIN = "ffmpeg"


def load_unicode_font(size: int = 16):
    for fp in [
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
    ]:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def get_video_stats(video_path: Path) -> dict:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return {"ok": False}
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    dur = frames / fps if fps > 0 else 0.0
    cap.release()
    return {"ok": True, "fps": round(fps, 2), "frames": frames, "width": w, "height": h, "duration_s": round(dur, 2)}


def make_contact_sheet(kf_dir: Path, out_sheet: Path, title: str, step_s: float = 0.5):
    imgs = sorted(kf_dir.glob("frame_*.jpg"))
    if not imgs:
        return
    cols, rows = 5, 4
    tw, th = 320, 180
    header_h = 38
    font_title = load_unicode_font(16)
    font_tag = load_unicode_font(13)
    canvas = Image.new("RGB", (cols * tw, header_h + rows * th), (20, 28, 44))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 9), title, fill=(255, 255, 255), font=font_title)

    for idx, img_path in enumerate(imgs[: cols * rows]):
        r, c = divmod(idx, cols)
        im = Image.open(img_path).convert("RGB").resize((tw, th), Image.Resampling.BILINEAR)
        d_im = ImageDraw.Draw(im)
        label = f"#{idx+1:02d} ({idx*step_s:.1f}s)"
        d_im.rectangle([4, 4, 114, 25], fill=(0, 0, 0))
        d_im.text((8, 6), label, fill=(255, 230, 80), font=font_tag)
        canvas.paste(im, (c * tw, header_h + r * th))

    out_sheet.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_sheet, quality=88)


def process_manifest(manifest_path: Path, base_dir: Path):
    items = json.loads(manifest_path.read_text(encoding="utf-8"))
    clips_dir = base_dir / "clips"
    keyframes_root = base_dir / "keyframes"
    sheets_dir = base_dir / "contact_sheets"
    clips_dir.mkdir(parents=True, exist_ok=True)
    keyframes_root.mkdir(parents=True, exist_ok=True)
    sheets_dir.mkdir(parents=True, exist_ok=True)

    summary_rows = []

    for item in items:
        clip_id = item["clip_id"]
        src_path = Path(item["raw_path"])
        start_s = float(item.get("start_s", 0.0))
        dur_s = float(item.get("duration_s", 10.0))

        out_clip = clips_dir / f"{clip_id}.mp4"
        kf_dir = keyframes_root / clip_id
        kf_dir.mkdir(parents=True, exist_ok=True)
        only_set = set(os.environ.get("ONLY_CLIPS", "").split(",")) - {""}
        if not only_set or clip_id in only_set:
            for old in kf_dir.glob("*.jpg"):
                old.unlink()

            # 1. Cut 5fps 1280px H.264 clip without audio
            extra_vf = item.get("crop_vf", "")
            vf_clip = f"{extra_vf},fps=5,scale=1280:-2" if extra_vf else "fps=5,scale=1280:-2"
            cmd_clip = [
                FFMPEG_BIN,
                "-y",
                "-ss", str(start_s),
                "-i", str(src_path),
                "-t", str(dur_s),
                "-vf", vf_clip,
                "-an",
                "-c:v", "libx264",
                "-crf", "20",
                "-pix_fmt", "yuv420p",
                str(out_clip),
            ]
            subprocess.run(cmd_clip, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

            # 2. Extract exact 20 keyframes across dur_s (e.g., 5fps for 4s, 2fps for 10s), 1280px wide
            kf_fps = max(2.0, round(20.5 / dur_s, 3)) if dur_s < 9.5 else 2.0
            vf_kf = f"{extra_vf},fps={kf_fps},scale=1280:-2" if extra_vf else f"fps={kf_fps},scale=1280:-2"
            cmd_kf = [
                FFMPEG_BIN,
                "-y",
                "-ss", str(start_s),
                "-i", str(src_path),
                "-t", str(dur_s),
                "-vf", vf_kf,
                "-frames:v", "20",
                "-q:v", "2",
                str(kf_dir / "frame_%03d.jpg"),
            ]
            subprocess.run(cmd_kf, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

        kf_files = sorted(kf_dir.glob("frame_*.jpg"))
        stats = get_video_stats(out_clip)

        # Compute motion & brightness check across keyframes
        gray_means = []
        diffs = []
        prev_arr = None
        for kp in kf_files:
            arr = np.array(Image.open(kp).convert("L"), dtype=np.float32)
            gray_means.append(float(arr.mean()))
            if prev_arr is not None and prev_arr.shape == arr.shape:
                diffs.append(float(np.abs(arr - prev_arr).mean()))
            prev_arr = arr

        sheet_path = sheets_dir / f"{clip_id}_sheet.jpg"
        if not only_set or clip_id in only_set or not sheet_path.exists():
            step_s = round(dur_s / 20.0, 2)
            make_contact_sheet(
                kf_dir,
                sheet_path,
                f"{clip_id} | {item['role']} | {item['scene_type']} | {item['source_short']} ({item['license']})",
                step_s=step_s,
            )

        row = {
            "clip_id": clip_id,
            "role": item["role"],
            "scene_type": item["scene_type"],
            "road_elements": item["road_elements"],
            "clip_file": f"clips/{clip_id}.mp4",
            "keyframes_dir": f"keyframes/{clip_id}/",
            "num_keyframes": len(kf_files),
            "clip_frames_5fps": stats.get("frames", 0),
            "resolution": f"{stats.get('width')}x{stats.get('height')}",
            "duration_s": stats.get("duration_s", 0.0),
            "mean_brightness": round(float(np.mean(gray_means)) if gray_means else 0.0, 1),
            "mean_frame_diff": round(float(np.mean(diffs)) if diffs else 0.0, 2),
            "source_name": item["source_name"],
            "source_url": item["source_url"],
            "license": item["license"],
        }
        summary_rows.append(row)
        print(
            f"[OK] {clip_id}: {stats.get('width')}x{stats.get('height')}, "
            f"{stats.get('frames')} frames @ 5fps, {len(kf_files)} keyframes, "
            f"brightness={row['mean_brightness']}, motion={row['mean_frame_diff']}"
        )

    csv_path = base_dir / "dataset_manifest.csv"
    if summary_rows:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
            writer.writeheader()
            writer.writerows(summary_rows)
        print(f"\nSaved manifest to {csv_path}")


if __name__ == "__main__":
    manifest_arg = Path(sys.argv[1])
    base_arg = Path(sys.argv[2])
    process_manifest(manifest_arg, base_arg)
