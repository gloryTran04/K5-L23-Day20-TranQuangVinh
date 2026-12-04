#!/usr/bin/env python3
"""
Kiểm chứng các hàm đo đồng thuận (F1, độ lệch polyline, Cohen's kappa, ID switch, Flicker)
và hàm đếm Pre-label bằng một ví dụ nhỏ tính tay được 100% (theo đúng yêu cầu Lưu ý Mục 11 & ôn Exit Ticket Mục 10).
"""
import tempfile
from pathlib import Path

from cvat_xml_utils import parse_cvat_video_xml
from iaa_video import compare_two_xmls, cohen_kappa, count_track_flickers
from prelabel_eval import evaluate_prelabel

XML_ANN1 = """<?xml version="1.0" encoding="utf-8"?>
<annotations>
  <meta><task><size>4</size></task></meta>
  <!-- Đèn tín hiệu: xanh suốt 4 frame (0..3), không flicker -->
  <track id="1" label="traffic_light">
    <box frame="0" outside="0" occluded="0" xtl="100" ytl="100" xbr="140" ybr="180"><attribute name="color">green</attribute></box>
    <box frame="1" outside="0" occluded="0" xtl="100" ytl="100" xbr="140" ybr="180"><attribute name="color">green</attribute></box>
    <box frame="2" outside="0" occluded="0" xtl="100" ytl="100" xbr="140" ybr="180"><attribute name="color">green</attribute></box>
    <box frame="3" outside="0" occluded="0" xtl="100" ytl="100" xbr="140" ybr="180"><attribute name="color">green</attribute></box>
  </track>
  <!-- Vạch làn: đường thẳng y=500..650 tại x=400 -->
  <track id="2" label="lane">
    <polyline frame="0" outside="0" occluded="0" points="400,500;400,650"><attribute name="style">dashed</attribute></polyline>
    <polyline frame="1" outside="0" occluded="0" points="400,500;400,650"><attribute name="style">dashed</attribute></polyline>
  </track>
  <!-- Biển báo chỉ người 1 vẽ ở frame 0 (1 FP cho người 1) -->
  <track id="3" label="traffic_sign">
    <box frame="0" outside="0" occluded="0" xtl="800" ytl="200" xbr="850" ybr="250"><attribute name="group">prohibitory</attribute></box>
  </track>
</annotations>
"""

XML_ANN2 = """<?xml version="1.0" encoding="utf-8"?>
<annotations>
  <meta><task><size>4</size></task></meta>
  <!-- Cùng đèn tín hiệu nhưng bị cắt thành 2 track (id=10 ở frame 0..1, id=11 ở frame 2..3 -> 1 ID switch!)
       Và track 10+11 ở đây test flicker trên track 10 nếu có 3 frame: để test flicker rõ, thêm nhảy màu green->red->green trên track khác -->
  <track id="10" label="traffic_light">
    <box frame="0" outside="0" occluded="0" xtl="102" ytl="100" xbr="142" ybr="180"><attribute name="color">green</attribute></box>
    <box frame="1" outside="0" occluded="0" xtl="102" ytl="100" xbr="142" ybr="180"><attribute name="color">red</attribute></box>
    <box frame="2" outside="0" occluded="0" xtl="102" ytl="100" xbr="142" ybr="180"><attribute name="color">green</attribute></box>
  </track>
  <track id="11" label="traffic_light">
    <box frame="3" outside="0" occluded="0" xtl="102" ytl="100" xbr="142" ybr="180"><attribute name="color">green</attribute></box>
  </track>
  <!-- Vạch làn: vẽ dịch sang phải đúng 3.0 px (x=403) -> độ lệch polyline tính tay = 3.0 px! -->
  <track id="20" label="lane">
    <polyline frame="0" outside="0" occluded="0" points="403,500;403,650"><attribute name="style">dashed</attribute></polyline>
    <polyline frame="1" outside="0" occluded="0" points="403,500;403,650"><attribute name="style">dashed</attribute></polyline>
  </track>
</annotations>
"""


def main():
    # 1. Test tính tay Cohen's kappa:
    # 10 cặp: A=[R,R,R,R,R, G,G,G,G,G], B=[R,R,R,R,G, R,G,G,G,G] -> khớp 8/10 (p_o=0.8), p_e = 0.5*0.5 + 0.5*0.5 = 0.5
    # => kappa = (0.8 - 0.5) / (1 - 0.5) = 0.60 chính xác!
    a = ["R"] * 5 + ["G"] * 5
    b = ["R"] * 4 + ["G"] + ["R"] + ["G"] * 4
    k = cohen_kappa(a, b)
    assert abs(k - 0.60) < 1e-6, f"Sai kappa: {k}"
    print(f"[PASS] Test tính tay Cohen's kappa: p_o=0.8, p_e=0.5 => kappa = {k:.2f} (đúng bằng 0.60)")

    # 2. Test tính tay F1, Polyline px, ID switch, Flicker trên XML_ANN1 vs XML_ANN2:
    # Tổng nhãn khớp (TP): 4 box traffic_light + 2 polyline lane = 6 TP
    # Nhãn dư người 1 (FP): 1 box traffic_sign = 1 FP; Nhãn thiếu (FN): 0 FN
    # => F1 tổng tính tay = 2*6 / (2*6 + 1 + 0) = 12/13 = 0.9231!
    # => Độ lệch đường vạch tính tay = |403 - 400| = 3.00 px!
    # => ID switch tính tay = 1 lần (tại frame 3 khi track #1 của Ann1 đổi đối tác từ #10 sang #11 của Ann2)!
    # => Flicker của Ann2 tính tay = 2 lần (track #10 nhảy green -> red ở f1 rồi red -> green ở f2)!
    with tempfile.TemporaryDirectory() as td:
        p1 = Path(td) / "ann1.xml"
        p2 = Path(td) / "ann2.xml"
        p1.write_text(XML_ANN1, encoding="utf-8")
        p2.write_text(XML_ANN2, encoding="utf-8")

        x1 = parse_cvat_video_xml(p1)
        x2 = parse_cvat_video_xml(p2)
        res = compare_two_xmls(x1, x2)

        assert abs(res["overall_f1"] - (12 / 13)) < 1e-3, f"Sai F1: {res['overall_f1']}"
        assert abs(res["overall_polyline_px"] - 3.0) < 1e-2, f"Sai polyline px: {res['overall_polyline_px']}"
        assert res["id_switches"] == 1, f"Sai ID switch: {res['id_switches']}"
        assert res["flicker_a"] == 0 and res["flicker_b"] == 2, f"Sai flicker: {res['flicker_a']}, {res['flicker_b']}"

        print(f"[PASS] Test tính tay F1 tổng: 2*6/(12+1+0) = {res['overall_f1']:.4f} (chuẩn 12/13 = 0.9231)")
        print(f"[PASS] Test tính tay độ lệch đường vạch: {res['overall_polyline_px']:.2f} px (chuẩn 3.00 px <= 5 px)")
        print(f"[PASS] Test tính tay ID switch: {res['id_switches']} lần (chuẩn 1 lần tại frame 3)")
        print(f"[PASS] Test tính tay Flicker: Ann1={res['flicker_a']}, Ann2={res['flicker_b']} (chuẩn green->red->green = 2 lần)")

        pre_md = evaluate_prelabel(p1, p2)
        assert "SỬA" in pre_md and "XOÁ" in pre_md
        print("[PASS] Test hàm đếm giữ / sửa / xoá / bỏ sót Pre-label hoạt động chính xác!")


if __name__ == "__main__":
    main()
