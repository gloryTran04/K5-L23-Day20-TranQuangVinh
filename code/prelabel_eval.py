#!/usr/bin/env python3
"""
Đánh giá chất lượng Pre-label trên 1 clip (Task 2):
So sánh file XML do model sinh ra (prelabel.xml) với file XML sau khi người đã sửa (edited.xml).
Đếm từng track thuộc 4 nhóm:
  - accept (giữ nguyên: khớp hình IoU >= 0.90 và không đổi thuộc tính)
  - edit   (sửa: khớp vật IoU >= 0.35 ở >= 30% số frame nhưng đã chỉnh hình hoặc thuộc tính)
  - delete (xoá: track của model không còn khớp với track nào trong bản người sửa)
  - missed (bỏ sót: track mới do người phải tự vẽ thêm)

Cách chạy:
  python3 code/prelabel_eval.py prelabel.xml edited.xml
"""
import argparse
from pathlib import Path
from typing import Dict, Any

from cvat_xml_utils import parse_cvat_video_xml, shape_similarity


def track_overlap_stats(tr_pre: Dict[str, Any], tr_ed: Dict[str, Any]):
    if tr_pre["label"] != tr_ed["label"]:
        return 0.0, 0.0, False
    f_pre = set(tr_pre["frames"].keys())
    f_ed = set(tr_ed["frames"].keys())
    union_f = f_pre | f_ed
    inter_f = f_pre & f_ed
    if not inter_f or not union_f:
        return 0.0, 0.0, False
    scores = []
    same_attrs = True
    for f in inter_f:
        sc, _ = shape_similarity(tr_pre["frames"][f], tr_ed["frames"][f])
        scores.append(sc)
        if tr_pre["frames"][f]["attributes"] != tr_ed["frames"][f]["attributes"]:
            same_attrs = False
    mean_iou = sum(scores) / len(scores)
    temporal_cov = len(inter_f) / len(union_f)
    return mean_iou, temporal_cov, (same_attrs and f_pre == f_ed)


def evaluate_prelabel(pre_path: Path, ed_path: Path) -> str:
    pre = parse_cvat_video_xml(pre_path)
    ed = parse_cvat_video_xml(ed_path)

    pre_tracks = pre["tracks"]
    ed_tracks = ed["tracks"]

    pairs = []
    for ip, tp in enumerate(pre_tracks):
        for ie, te in enumerate(ed_tracks):
            miou, tcov, exact_attr = track_overlap_stats(tp, te)
            if miou >= 0.35 and tcov >= 0.25:
                pairs.append((miou * tcov, miou, tcov, exact_attr, ip, ie))
    pairs.sort(key=lambda x: x[0], reverse=True)

    used_p, used_e = set(), set()
    accept_cnt = edit_cnt = 0
    details = []

    for _, miou, tcov, exact_attr, ip, ie in pairs:
        if ip in used_p or ie in used_e:
            continue
        used_p.add(ip)
        used_e.add(ie)
        lb = pre_tracks[ip]["label"]
        if miou >= 0.90 and tcov >= 0.95 and exact_attr:
            accept_cnt += 1
            details.append(f"- Track pre #{pre_tracks[ip]['id']} (`{lb}`): **GIỮ (accept)** (IoU={miou:.2f})")
        else:
            edit_cnt += 1
            details.append(f"- Track pre #{pre_tracks[ip]['id']} (`{lb}`): **SỬA (edit)** (IoU={miou:.2f}, cov={tcov:.2f})")

    delete_cnt = len(pre_tracks) - len(used_p)
    missed_cnt = len(ed_tracks) - len(used_e)

    for ip, tp in enumerate(pre_tracks):
        if ip not in used_p:
            details.append(f"- Track pre #{tp['id']} (`{tp['label']}`): **XOÁ (delete)**")
    for ie, te in enumerate(ed_tracks):
        if ie not in used_e:
            details.append(f"- Track mới #{te['id']} (`{te['label']}`): **BỎ SÓT (missed — người vẽ thêm)**")

    total_pre = max(1, len(pre_tracks))
    lines = [
        "# Báo cáo đánh giá Pre-label (Task 2)",
        f"- Tổng track do model sinh: **{len(pre_tracks)}** | Tổng track sau khi sửa: **{len(ed_tracks)}**\n",
        "| Phân loại | Số lượng track | Tỉ lệ (trên tổng pre-label) |",
        "| :--- | :---: | :---: |",
        f"| **Giữ (`accept`)** | {accept_cnt} | {accept_cnt*100/total_pre:.1f}% |",
        f"| **Sửa (`edit`)** | {edit_cnt} | {edit_cnt*100/total_pre:.1f}% |",
        f"| **Xoá (`delete`)** | {delete_cnt} | {delete_cnt*100/total_pre:.1f}% |",
        f"| **Bỏ sót (`missed`)** | {missed_cnt} | — (vẽ mới) |",
        "\n### Chi tiết từng track:",
        *details,
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prelabel_xml")
    ap.add_argument("edited_xml")
    args = ap.parse_args()
    print(evaluate_prelabel(Path(args.prelabel_xml), Path(args.edited_xml)))
