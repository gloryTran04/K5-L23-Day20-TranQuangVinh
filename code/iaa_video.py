#!/usr/bin/env python3
"""
Đo mức đồng thuận (IAA) trên file export 'CVAT for video 1.1' (.xml) cho Task 4 & Task 6.
Tính đủ 5 chỉ số bắt buộc:
  1. F1 theo từng lớp & trung bình (IoU >= 0.5 cho box/polygon; khoảng cách <= 15px cho polyline)
  2. Độ lệch đường vạch trung bình (px) cho các lớp polyline (lane, road_curb, stop_line, crosswalk...)
  3. Cohen's kappa cho các thuộc tính trên các cặp nhãn đã khớp
  4. ID switch (số lần đổi cặp ID đối ứng giữa các frame liên tiếp)
  5. Flicker (số lần thuộc tính nhảy qua lại giữa 2 frame liền nhau trên từng track)

Cách chạy:
  python3 code/iaa_video.py cvat_export/teamA_c01_annotator1.xml cvat_export/teamA_c01_annotator2.xml
  # Hoặc chạy 3 người cùng lúc (tính trung bình từng cặp):
  python3 code/iaa_video.py ann1.xml ann2.xml ann3.xml --out iaa_v0_summary.md
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Tuple, Any

from cvat_xml_utils import parse_cvat_video_xml, shape_similarity


def cohen_kappa(y1: List[str], y2: List[str]) -> float:
    """Tính Cohen's kappa chuẩn xác: kappa = (p_o - p_e) / (1 - p_e)."""
    n = len(y1)
    if n == 0:
        return 1.0
    cats = sorted(set(y1) | set(y2))
    if len(cats) <= 1:
        # Cả hai người đều gán cùng 1 giá trị duy nhất trên mọi cặp khớp
        return 1.0
    agree = sum(1 for a, b in zip(y1, y2) if a == b)
    p_o = agree / n
    c1 = Counter(y1)
    c2 = Counter(y2)
    p_e = sum((c1[k] / n) * (c2[k] / n) for k in cats)
    if abs(1.0 - p_e) < 1e-12:
        return 1.0
    return (p_o - p_e) / (1.0 - p_e)


def count_track_flickers(parsed_xml: Dict[str, Any], ignore_attrs=("occluded",)) -> Tuple[int, List[str]]:
    """
    Đếm số lần thuộc tính nhảy qua lại trên cùng một track giữa các frame liên tiếp.
    (Lưu ý: nếu thuộc tính chỉ đổi 1 lần duy nhất rồi giữ nguyên tới cuối clip — ví dụ đèn đỏ -> xanh thật —
    thì KHÔNG tính là lỗi flicker; nếu đổi >= 2 lần hoặc nhảy A -> B -> A thì tính mỗi lần nhảy dư là flicker).
    """
    total_flicker = 0
    details = []
    for tr in parsed_xml["tracks"]:
        f_indices = sorted(tr["frames"].keys())
        if len(f_indices) < 2:
            continue
        all_keys = set()
        for f in f_indices:
            all_keys.update(tr["frames"][f]["attributes"].keys())
        for k in sorted(all_keys):
            if k in ignore_attrs:
                continue
            seq = [tr["frames"][f]["attributes"].get(k, "") for f in f_indices]
            transitions = []
            for idx in range(1, len(seq)):
                if seq[idx] != seq[idx - 1]:
                    transitions.append(f_indices[idx])
            # Đổi >= 2 lần trên 1 clip ngắn 4-10s (ví dụ đỏ -> xanh -> đỏ) là flicker rõ rệt
            if len(transitions) >= 2:
                total_flicker += len(transitions)
                details.append(f"Track #{tr['id']} ({tr['label']}.{k}): đổi {len(transitions)} lần tại frame {transitions}")
    return total_flicker, details


def compare_two_xmls(xml_a: Dict[str, Any], xml_b: Dict[str, Any], iou_thresh: float = 0.5) -> Dict[str, Any]:
    num_frames = max(xml_a["num_frames"], xml_b["num_frames"])

    # Gom shape theo (frame, label)
    by_fl_a: Dict[Tuple[int, str], List[Dict[str, Any]]] = defaultdict(list)
    by_fl_b: Dict[Tuple[int, str], List[Dict[str, Any]]] = defaultdict(list)
    labels = set()

    for tr in xml_a["tracks"]:
        labels.add(tr["label"])
        for f, sh in tr["frames"].items():
            by_fl_a[(f, tr["label"])].append(sh)

    for tr in xml_b["tracks"]:
        labels.add(tr["label"])
        for f, sh in tr["frames"].items():
            by_fl_b[(f, tr["label"])].append(sh)

    class_stats: Dict[str, Dict[str, Any]] = {
        lb: {"tp": 0, "fp": 0, "fn": 0, "poly_dists": []} for lb in sorted(labels)
    }
    attr_pairs: Dict[str, Tuple[List[str], List[str]]] = defaultdict(lambda: ([], []))
    frame_f1_tracker: List[Tuple[int, str, float]] = []

    # Theo dõi ánh xạ track_id_A -> track_id_B qua thời gian để đếm ID switch
    last_matched_b_for_a: Dict[Tuple[str, int], int] = {}
    last_matched_a_for_b: Dict[Tuple[str, int], int] = {}
    id_switches = 0

    for f in range(num_frames):
        for lb in sorted(labels):
            list_a = by_fl_a.get((f, lb), [])
            list_b = by_fl_b.get((f, lb), [])
            if not list_a and not list_b:
                continue

            # Tính ma trận tương đồng và ghép tham lam từ cao xuống thấp (IoU >= 0.5)
            candidates = []
            for ia, sa in enumerate(list_a):
                for ib, sb in enumerate(list_b):
                    score, pdist = shape_similarity(sa, sb)
                    if score >= iou_thresh:
                        candidates.append((score, pdist, ia, ib))
            candidates.sort(key=lambda x: x[0], reverse=True)

            used_a, used_b = set(), set()
            matches = []
            for score, pdist, ia, ib in candidates:
                if ia not in used_a and ib not in used_b:
                    used_a.add(ia)
                    used_b.add(ib)
                    matches.append((ia, ib, score, pdist))

            tp = len(matches)
            fp = len(list_a) - tp
            fn = len(list_b) - tp
            class_stats[lb]["tp"] += tp
            class_stats[lb]["fp"] += fp
            class_stats[lb]["fn"] += fn

            denom = 2 * tp + fp + fn
            f_f1 = (2 * tp / denom) if denom > 0 else 1.0
            frame_f1_tracker.append((f, lb, f_f1))

            for ia, ib, score, pdist in matches:
                sa, sb = list_a[ia], list_b[ib]
                if pdist >= 0.0:
                    class_stats[lb]["poly_dists"].append(pdist)

                # Kiểm tra ID switch giữa 2 người qua các frame
                key_a = (lb, sa["track_id"])
                key_b = (lb, sb["track_id"])
                if key_a in last_matched_b_for_a and last_matched_b_for_a[key_a] != sb["track_id"]:
                    id_switches += 1
                elif key_b in last_matched_a_for_b and last_matched_a_for_b[key_b] != sa["track_id"]:
                    id_switches += 1
                last_matched_b_for_a[key_a] = sb["track_id"]
                last_matched_a_for_b[key_b] = sa["track_id"]

                # Gom các thuộc tính chung để tính Cohen's kappa
                common_attrs = set(sa["attributes"].keys()) | set(sb["attributes"].keys())
                for ak in sorted(common_attrs):
                    va = sa["attributes"].get(ak, "")
                    vb = sb["attributes"].get(ak, "")
                    full_key = f"{lb}.{ak}"
                    attr_pairs[full_key][0].append(va)
                    attr_pairs[full_key][1].append(vb)
                    attr_pairs["__ALL__"][0].append(f"{lb}:{ak}={va}")
                    attr_pairs["__ALL__"][1].append(f"{lb}:{ak}={vb}")

    # Tổng hợp F1 theo lớp
    per_class = {}
    total_tp = total_fp = total_fn = 0
    all_poly_dists = []
    for lb, st in class_stats.items():
        tp, fp, fn = st["tp"], st["fp"], st["fn"]
        total_tp += tp
        total_fp += fp
        total_fn += fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        mean_poly = (sum(st["poly_dists"]) / len(st["poly_dists"])) if st["poly_dists"] else None
        if st["poly_dists"]:
            all_poly_dists.extend(st["poly_dists"])
        per_class[lb] = {
            "tp": tp, "fp": fp, "fn": fn,
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "polyline_px": round(mean_poly, 2) if mean_poly is not None else None,
        }

    overall_f1 = (2 * total_tp / (2 * total_tp + total_fp + total_fn)) if (2 * total_tp + total_fp + total_fn) > 0 else 0.0
    overall_poly_px = round(sum(all_poly_dists) / len(all_poly_dists), 2) if all_poly_dists else None

    kappas = {}
    for ak, (l1, l2) in attr_pairs.items():
        if len(l1) >= 2:
            kappas[ak] = round(cohen_kappa(l1, l2), 4)

    fl_a, _ = count_track_flickers(xml_a)
    fl_b, _ = count_track_flickers(xml_b)

    # Tìm 3 chỗ đồng thuận thấp nhất
    lowest_spots = sorted(frame_f1_tracker, key=lambda x: x[2])[:5]

    return {
        "overall_f1": round(overall_f1, 4),
        "overall_polyline_px": overall_poly_px,
        "overall_kappa": kappas.get("__ALL__", 1.0),
        "attr_kappas": {k: v for k, v in kappas.items() if k != "__ALL__"},
        "id_switches": id_switches,
        "flicker_a": fl_a,
        "flicker_b": fl_b,
        "per_class": per_class,
        "lowest_spots": lowest_spots,
    }


def format_markdown_report(pair_results: List[Tuple[str, str, Dict[str, Any]]]) -> str:
    lines = ["# Kết quả đo đồng thuận (IAA Video)\n"]
    avg_f1 = sum(r["overall_f1"] for _, _, r in pair_results) / len(pair_results)
    avg_kappa = sum(r["overall_kappa"] for _, _, r in pair_results) / len(pair_results)
    poly_vals = [r["overall_polyline_px"] for _, _, r in pair_results if r["overall_polyline_px"] is not None]
    avg_poly = round(sum(poly_vals) / len(poly_vals), 2) if poly_vals else "N/A"
    total_idsw = sum(r["id_switches"] for _, _, r in pair_results)
    total_flicker = sum(r["flicker_a"] + r["flicker_b"] for _, _, r in pair_results)

    lines.append("## 1. Bảng tổng hợp 5 chỉ số bắt buộc")
    lines.append("| Cặp so sánh | F1 tổng | Độ lệch vạch (px) | Cohen's kappa | ID switch | Flicker |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for na, nb, r in pair_results:
        pv = f"{r['overall_polyline_px']} px" if r["overall_polyline_px"] is not None else "N/A"
        lines.append(f"| `{na}` vs `{nb}` | **{r['overall_f1']:.3f}** | {pv} | **{r['overall_kappa']:.3f}** | {r['id_switches']} | {r['flicker_a'] + r['flicker_b']} |")
    if len(pair_results) > 1:
        lines.append(f"| **Trung bình / Tổng** | **{avg_f1:.3f}** | **{avg_poly}** | **{avg_kappa:.3f}** | **{total_idsw}** | **{total_flicker}** |")

    lines.append("\n## 2. Chi tiết F1 theo từng lớp (cặp đầu tiên / đại diện)")
    first_r = pair_results[0][2]
    lines.append("| Lớp nhãn | TP | FP | FN | Precision | Recall | F1 | Lệch polyline (px) |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for lb, st in first_r["per_class"].items():
        pv = f"{st['polyline_px']} px" if st["polyline_px"] is not None else "—"
        lines.append(f"| `{lb}` | {st['tp']} | {st['fp']} | {st['fn']} | {st['precision']:.3f} | {st['recall']:.3f} | **{st['f1']:.3f}** | {pv} |")

    if first_r["attr_kappas"]:
        lines.append("\n## 3. Cohen's kappa theo từng thuộc tính")
        for ak, kv in first_r["attr_kappas"].items():
            lines.append(f"- `{ak}`: **{kv:.3f}**")

    lines.append("\n## 4. Gợi ý 3 điểm đồng thuận thấp nhất cần đưa vào Triage (Task 5)")
    low_classes = sorted(first_r["per_class"].items(), key=lambda kv: kv[1]["f1"])[:3]
    for idx, (lb, st) in enumerate(low_classes, 1):
        lines.append(f"{idx}. Lớp `{lb}` (F1 = `{st['f1']:.3f}`, FP={st['fp']}, FN={st['fn']})")
    if first_r["lowest_spots"]:
        spots_str = ", ".join(f"frame {f} (`{lb}` F1={val:.2f})" for f, lb, val in first_r["lowest_spots"][:3])
        lines.append(f"- Các frame lệch mạnh nhất: {spots_str}")

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Đo đồng thuận IAA giữa 2 hoặc nhiều file CVAT XML 1.1")
    parser.add_argument("xml_files", nargs="+", help="Đường dẫn tới ít nhất 2 file .xml (ví dụ ann1.xml ann2.xml)")
    parser.add_argument("--out", default="", help="Ghi kết quả Markdown ra file (tùy chọn)")
    args = parser.parse_args()

    if len(args.xml_files) < 2:
        raise SystemExit("Cần truyền ít nhất 2 file XML để so sánh!")

    parsed = [(Path(p).stem, parse_cvat_video_xml(Path(p))) for p in args.xml_files]
    pair_results = []
    for (na, xa), (nb, xb) in combinations(parsed, 2):
        res = compare_two_xmls(xa, xb)
        pair_results.append((na, nb, res))

    md = format_markdown_report(pair_results)
    print(md)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"Đã lưu báo cáo vào: {args.out}")


if __name__ == "__main__":
    main()
