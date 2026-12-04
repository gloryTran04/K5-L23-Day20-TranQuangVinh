#!/usr/bin/env python3
"""
Công cụ làm mờ biển số xe, mặt người và dải chữ GPS/timestamp (tuân thủ mã QCD-26)
trước khi chèn ảnh vào Google Form đề xuất sửa Guideline hoặc Slide thuyết trình (present.pdf).

Cách chạy:
  # Làm mờ theo các khung toạ độ x1,y1,x2,y2 truyền vào:
  python3 code/blur_privacy.py frames/c01/teamA_c01_015.jpg form_evidence/c01_f15_blurred.jpg --box 480,530,720,660 --box 920,520,1250,700
  # Hoặc chế độ tự động làm mờ vùng biển số trung tâm-dưới và góc timestamp:
  python3 code/blur_privacy.py frames/c07/teamA_c07_010.jpg form_evidence/c07_f10_blurred.jpg --auto-Timestamp
"""
import argparse
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw


def blur_regions(in_path: Path, out_path: Path, boxes, blur_radius: int = 18, outline: bool = False):
    im = Image.open(in_path).convert("RGB")
    w, h = im.size
    for (x1, y1, x2, y2) in boxes:
        x1, y1 = max(0, int(x1)), max(0, int(y1))
        x2, y2 = min(w, int(x2)), min(h, int(y2))
        if x2 <= x1 or y2 <= y1:
            continue
        crop = im.crop((x1, y1, x2, y2)).filter(ImageFilter.GaussianBlur(radius=blur_radius))
        im.paste(crop, (x1, y1))
        if outline:
            d = ImageDraw.Draw(im)
            d.rectangle([x1, y1, x2, y2], outline=(255, 210, 60), width=2)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, quality=90)
    print(f"[QCD-26 OK] Đã xuất ảnh làm mờ riêng tư: {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_img")
    ap.add_argument("output_img")
    ap.add_argument("--box", action="append", default=[], help="Toạ độ x1,y1,x2,y2 cần làm mờ (có thể truyền nhiều lần)")
    ap.add_argument("--auto-timestamp", action="store_true", help="Làm mờ thêm góc phải dưới chứa GPS/timestamp")
    args = ap.parse_args()

    im = Image.open(args.input_img)
    w, h = im.size
    boxes = []
    for b_str in args.box:
        coords = [float(v) for v in b_str.split(",")]
        if len(coords) == 4:
            boxes.append(tuple(coords))
    if args.auto_timestamp:
        boxes.append((int(w * 0.72), int(h * 0.88), w, h))

    blur_regions(Path(args.input_img), Path(args.output_img), boxes)


if __name__ == "__main__":
    main()
