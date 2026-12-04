#!/usr/bin/env python3
"""
Bộ hàm đọc file XML định dạng 'CVAT for video 1.1' (thuần Python chuẩn, không cần thư viện ngoài).
Hỗ trợ cả <box>, <polygon>, <polyline>, thuộc tính <attribute> và thuộc tính occluded.
"""
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple, Any


def parse_points(pts_str: str) -> List[Tuple[float, float]]:
    pts = []
    for pair in pts_str.strip().split(";"):
        pair = pair.strip()
        if not pair or "," not in pair:
            continue
        x_s, y_s = pair.split(",", 1)
        pts.append((float(x_s), float(y_s)))
    return pts


def shape_bbox(shape: Dict[str, Any]) -> Tuple[float, float, float, float]:
    stype = shape["type"]
    if stype == "box":
        return shape["xtl"], shape["ytl"], shape["xbr"], shape["ybr"]
    pts = shape.get("points", [])
    if not pts:
        return (0.0, 0.0, 0.0, 0.0)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def shape_centroid(shape: Dict[str, Any]) -> Tuple[float, float]:
    x1, y1, x2, y2 = shape_bbox(shape)
    if shape["type"] == "box" or not shape.get("points"):
        return ((x1 + x2) / 2.0, (y1 + y2) / 2.0)
    pts = shape["points"]
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def parse_cvat_video_xml(xml_path: Path) -> Dict[str, Any]:
    """
    Trả về dict:
      - tracks: list các track {id, label, frames: {frame_idx: shape_dict}}
      - num_frames: tổng số frame của clip
    Bỏ qua các shape có outside="1" theo đúng hướng dẫn Mục 11.
    """
    tree = ET.parse(str(xml_path))
    root = tree.getroot()

    num_frames = 20
    size_el = root.find(".//meta/task/size")
    if size_el is not None and size_el.text and size_el.text.strip().isdigit():
        num_frames = int(size_el.text.strip())

    tracks = []
    max_frame_seen = -1

    for tr_el in root.findall("track"):
        tid = int(tr_el.attrib.get("id", len(tracks)))
        label = tr_el.attrib.get("label", "unknown").strip()
        source = tr_el.attrib.get("source", "manual")
        frames_map: Dict[int, Dict[str, Any]] = {}

        for child in tr_el:
            tag = child.tag.lower()
            if tag not in ("box", "polygon", "polyline"):
                continue
            if child.attrib.get("outside", "0") == "1":
                continue
            frame_idx = int(child.attrib.get("frame", "0"))
            max_frame_seen = max(max_frame_seen, frame_idx)
            occluded = child.attrib.get("occluded", "0") == "1"
            keyframe = child.attrib.get("keyframe", "1") == "1"

            attrs: Dict[str, str] = {"occluded": "1" if occluded else "0"}
            for attr_el in child.findall("attribute"):
                aname = attr_el.attrib.get("name", "").strip()
                aval = (attr_el.text or "").strip()
                if aname:
                    attrs[aname] = aval

            sdata: Dict[str, Any] = {
                "track_id": tid,
                "label": label,
                "type": tag,
                "frame": frame_idx,
                "occluded": occluded,
                "keyframe": keyframe,
                "attributes": attrs,
            }
            if tag == "box":
                sdata["xtl"] = float(child.attrib["xtl"])
                sdata["ytl"] = float(child.attrib["ytl"])
                sdata["xbr"] = float(child.attrib["xbr"])
                sdata["ybr"] = float(child.attrib["ybr"])
            else:
                sdata["points"] = parse_points(child.attrib.get("points", ""))

            frames_map[frame_idx] = sdata

        if frames_map:
            tracks.append({
                "id": tid,
                "label": label,
                "source": source,
                "frames": frames_map,
            })

    # Hỗ trợ dự phòng nếu người dùng lỡ export định dạng CVAT for images 1.1 (<image id=...>)
    if not tracks and root.findall("image"):
        pseudo_id = 0
        for img_el in root.findall("image"):
            frame_idx = int(img_el.attrib.get("id", "0"))
            max_frame_seen = max(max_frame_seen, frame_idx)
            for child in img_el:
                tag = child.tag.lower()
                if tag not in ("box", "polygon", "polyline"):
                    continue
                label = child.attrib.get("label", "unknown").strip()
                occluded = child.attrib.get("occluded", "0") == "1"
                attrs = {"occluded": "1" if occluded else "0"}
                for attr_el in child.findall("attribute"):
                    aname = attr_el.attrib.get("name", "").strip()
                    if aname:
                        attrs[aname] = (attr_el.text or "").strip()
                sdata = {
                    "track_id": pseudo_id,
                    "label": label,
                    "type": tag,
                    "frame": frame_idx,
                    "occluded": occluded,
                    "keyframe": True,
                    "attributes": attrs,
                }
                if tag == "box":
                    sdata["xtl"] = float(child.attrib["xtl"])
                    sdata["ytl"] = float(child.attrib["ytl"])
                    sdata["xbr"] = float(child.attrib["xbr"])
                    sdata["ybr"] = float(child.attrib["ybr"])
                else:
                    sdata["points"] = parse_points(child.attrib.get("points", ""))
                tracks.append({
                    "id": pseudo_id,
                    "label": label,
                    "source": "image_mode",
                    "frames": {frame_idx: sdata},
                })
                pseudo_id += 1

    if max_frame_seen + 1 > num_frames:
        num_frames = max_frame_seen + 1

    return {"tracks": tracks, "num_frames": num_frames, "path": str(xml_path)}


def box_iou(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    ax1, ay1, ax2, ay2 = shape_bbox(a)
    bx1, by1, bx2, by2 = shape_bbox(b)
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    area_b = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)
    denom = area_a + area_b - inter
    return inter / denom if denom > 0 else 0.0


def _point_in_poly(x: float, y: float, poly: List[Tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def polygon_iou(a: Dict[str, Any], b: Dict[str, Any], grid_n: int = 48) -> float:
    if box_iou(a, b) == 0.0:
        return 0.0
    pa, pb = a.get("points", []), b.get("points", [])
    if len(pa) < 3 or len(pb) < 3:
        return box_iou(a, b)
    ax1, ay1, ax2, ay2 = shape_bbox(a)
    bx1, by1, bx2, by2 = shape_bbox(b)
    ux1, uy1 = min(ax1, bx1), min(ay1, by1)
    ux2, uy2 = max(ax2, bx2), max(ay2, by2)
    uw, uh = ux2 - ux1, uy2 - uy1
    if uw <= 1e-6 or uh <= 1e-6:
        return 0.0
    inter = 0
    union = 0
    for gy in range(grid_n):
        y = uy1 + (gy + 0.5) * uh / grid_n
        for gx in range(grid_n):
            x = ux1 + (gx + 0.5) * uw / grid_n
            in_a = _point_in_poly(x, y, pa)
            in_b = _point_in_poly(x, y, pb)
            if in_a or in_b:
                union += 1
                if in_a and in_b:
                    inter += 1
    return inter / union if union > 0 else 0.0


def _pt_to_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    if dx == 0.0 and dy == 0.0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def _resample_polyline(pts: List[Tuple[float, float]], n_samples: int = 25) -> List[Tuple[float, float]]:
    if len(pts) <= 1:
        return pts
    seg_lens = [math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    total = sum(seg_lens)
    if total <= 1e-6:
        return [pts[0]] * n_samples
    out = []
    for k in range(n_samples):
        target = total * k / (n_samples - 1)
        acc = 0.0
        for i, sl in enumerate(seg_lens):
            if acc + sl >= target or i == len(seg_lens) - 1:
                ratio = (target - acc) / sl if sl > 1e-6 else 0.0
                ratio = max(0.0, min(1.0, ratio))
                rx = pts[i][0] + ratio * (pts[i+1][0] - pts[i][0])
                ry = pts[i][1] + ratio * (pts[i+1][1] - pts[i][1])
                out.append((rx, ry))
                break
            acc += sl
    return out


def polyline_sym_dist(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    """Khoảng cách trung bình đối xứng (px) giữa 2 đường polyline."""
    pa, pb = a.get("points", []), b.get("points", [])
    if not pa or not pb:
        return 9999.0
    sa = _resample_polyline(pa, 25)
    sb = _resample_polyline(pb, 25)

    def mean_to_poly(samples: List[Tuple[float, float]], poly: List[Tuple[float, float]]) -> float:
        if len(poly) == 1:
            return sum(math.hypot(px - poly[0][0], py - poly[0][1]) for px, py in samples) / len(samples)
        d_sum = 0.0
        for px, py in samples:
            best = min(_pt_to_seg_dist(px, py, poly[i][0], poly[i][1], poly[i+1][0], poly[i+1][1]) for i in range(len(poly) - 1))
            d_sum += best
        return d_sum / len(samples)

    return 0.5 * (mean_to_poly(sa, pb) + mean_to_poly(sb, pa))


def shape_similarity(a: Dict[str, Any], b: Dict[str, Any], poly_thresh_px: float = 15.0) -> Tuple[float, float]:
    """
    Trả về (score_khớp_0_tới_1, khoảng_cách_polyline_px_hoặc_-1).
    - Với box: score = IoU (khớp khi >= 0.5)
    - Với polygon: score = Polygon IoU (khớp khi >= 0.5)
    - Với polyline: coi hai đường vạch là cùng một vạch khi lệch trung bình <= poly_thresh_px (15px),
      quy đổi ra pseudo-IoU >= 0.5 để dùng chung bộ ghép tham lam, đồng thời trả về độ lệch px chính xác.
    """
    if a["type"] != b["type"]:
        return 0.0, -1.0
    if a["type"] == "box":
        return box_iou(a, b), -1.0
    if a["type"] == "polygon":
        return polygon_iou(a, b), -1.0
    if a["type"] == "polyline":
        dist = polyline_sym_dist(a, b)
        if dist <= poly_thresh_px:
            score = 0.5 + 0.5 * (1.0 - dist / poly_thresh_px)
            return score, dist
        return max(0.0, 0.49 * (1.0 - min(dist, 60.0) / 60.0)), dist
    return 0.0, -1.0
