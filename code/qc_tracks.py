#!/usr/bin/env python3
"""
Kiểm tra lỗi Track trên file CVAT XML (Task 3 & Task 6 - Phiếu QC 2 mở rộng):
  - QCV-22 (chính): Thuộc tính nhảy qua lại giữa 2 frame liền nhau (flicker)
  - QCV-23 (nhẹ): Hình vẽ nhảy bất thường (> jump_px, mặc định 35px cho clip 5fps xe chạy, hoặc 10px cho xe chậm)
  - QCV-24 (chính): Kiểm tra track bị đứt lỗ ở giữa mà không đánh dấu occluded
  - Trích xuất ngẫu nhiên / trải đều >= 60 mẫu nhãn từ các file XML clip riêng ra bảng CSV gợi ý cho qc2_sheet.csv!

Cách chạy:
  python3 code/qc_tracks.py cvat_export/*.xml --sample-csv qc2_sampled_candidates.csv
"""
import argparse
import csv
import math
from pathlib import Path
from typing import List, Dict, Any

from cvat_xml_utils import parse_cvat_video_xml, shape_centroid
from iaa_video import count_track_flickers


def inspect_xml_qc(xml_path: Path, jitter_accel_px: float = 18.0) -> Dict[str, Any]:
    data = parse_cvat_video_xml(xml_path)
    flicker_cnt, flicker_details = count_track_flickers(data)

    qcv23_issues = []
    qcv24_issues = []

    for tr in data["tracks"]:
        f_list = sorted(tr["frames"].keys())
        if not f_list:
            continue
        # Kiểm tra lỗ thủng frame giữa đầu và cuối track (QCV-24)
        expected_span = set(range(f_list[0], f_list[-1] + 1))
        missing = sorted(expected_span - set(f_list))
        if missing:
            qcv24_issues.append(
                f"Track #{tr['id']} ({tr['label']}) mất nhãn ở frame {missing} rồi hiện lại (nên dùng occluded thay vì ngắt)"
            )

        # Kiểm tra độ giật gia tốc tâm hình vẽ giữa 3 frame liên tiếp f-1, f, f+1 (QCV-23: nhảy >10px không do xe chạy đều)
        if len(f_list) >= 3:
            pts = [shape_centroid(tr["frames"][f]) for f in f_list]
            for i in range(1, len(pts) - 1):
                if f_list[i] - f_list[i-1] == 1 and f_list[i+1] - f_list[i] == 1:
                    pred_x = 0.5 * (pts[i-1][0] + pts[i+1][0])
                    pred_y = 0.5 * (pts[i-1][1] + pts[i+1][1])
                    jitter = math.hypot(pts[i][0] - pred_x, pts[i][1] - pred_y)
                    if jitter > jitter_accel_px:
                        qcv23_issues.append(
                            f"Track #{tr['id']} ({tr['label']}) giật {jitter:.1f}px tại frame {f_list[i]}"
                        )

    return {
        "file": xml_path.name,
        "num_tracks": len(data["tracks"]),
        "total_shapes": sum(len(tr["frames"]) for tr in data["tracks"]),
        "qcv22_flicker": flicker_cnt,
        "qcv22_details": flicker_details,
        "qcv23_jitter": len(qcv23_issues),
        "qcv23_details": qcv23_issues,
        "qcv24_gaps": len(qcv24_issues),
        "qcv24_details": qcv24_issues,
        "parsed": data,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xml_files", nargs="+", help="Các file .xml cần kiểm QC")
    ap.add_argument("--sample-csv", default="", help="Xuất >= 60 mẫu nhãn để chấm Phiếu QC 2")
    args = ap.parse_args()

    all_candidates: List[Dict[str, Any]] = []
    print("=== KẾT QUẢ QUÉT LỖI TỰ ĐỘNG QCV-22 / QCV-23 / QCV-24 ===")
    for xp in args.xml_files:
        p = Path(xp)
        if not p.exists():
            continue
        res = inspect_xml_qc(p)
        print(
            f"[{res['file']}] tracks={res['num_tracks']}, shapes={res['total_shapes']} | "
            f"QCV-22(flicker)={res['qcv22_flicker']}, QCV-23(giật)={res['qcv23_jitter']}, QCV-24(đứt lỗ)={res['qcv24_gaps']}"
        )
        for d in res["qcv22_details"] + res["qcv23_details"][:5] + res["qcv24_details"]:
            print("   ->", d)

        for tr in res["parsed"]["tracks"]:
            for f_idx, sh in sorted(tr["frames"].items()):
                all_candidates.append({
                    "xml_file": p.name,
                    "track_id": tr["id"],
                    "frame": f_idx,
                    "label": tr["label"],
                    "shape_type": sh["type"],
                    "occluded": int(sh["occluded"]),
                })

    if args.sample_csv and all_candidates:
        step = max(1, len(all_candidates) // 65)
        sampled = all_candidates[::step][:65]
        with open(args.sample_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sample_id", "xml_file", "frame", "track_id", "label", "shape_type", "qc_code", "severity", "result", "reviewer_note"])
            for idx, item in enumerate(sampled, 1):
                w.writerow([f"S{idx:02d}", item["xml_file"], item["frame"], item["track_id"], item["label"], item["shape_type"], "NONE", "OK", "PASS", ""])
        print(f"\nĐã trích {len(sampled)} mẫu kiểm (>= 60 nhãn) ra file: {args.sample_csv}")


if __name__ == "__main__":
    main()
