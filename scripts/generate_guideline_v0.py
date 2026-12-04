#!/usr/bin/env python3
"""
Generate Guideline v0 for Lab Day 20 (Road/SVM Video Labeling Workshop):
- guideline_v0.docx (Native OOXML Word document: Page 1 Core Spec + Page 2 Detailed Annotator Guide)
- guideline_v0.md   (Markdown source for easy v0 -> v1 diffing)
- cvat_labels_v0.json (Ready-to-paste CVAT Raw Label Constructor config)
"""
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

BASE_DIR = Path("/Users/macintoshhd/Documents/Vin AI Lab/Day20")


def w_rpr(font="Arial", size_half_pt=18, bold=False, italic=False, color="222222", fill=None):
    parts = [
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>',
        f'<w:sz w:val="{size_half_pt}"/><w:szCs w:val="{size_half_pt}"/>',
        f'<w:color w:val="{color}"/>',
    ]
    if bold:
        parts.append("<w:b/><w:bCs/>")
    if italic:
        parts.append("<w:i/><w:iCs/>")
    if fill:
        parts.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>')
    return f"<w:rPr>{''.join(parts)}</w:rPr>"


def run(text, font="Arial", size=9.0, bold=False, italic=False, color="222222", fill=None):
    sz = int(round(size * 2))
    parts = text.split("\n")
    inner = []
    for idx, part in enumerate(parts):
        if idx > 0:
            inner.append("<w:br/>")
        if part:
            t = escape(part)
            space = ' xml:space="preserve"' if (part.startswith(" ") or part.endswith(" ")) else ""
            inner.append(f"<w:t{space}>{t}</w:t>")
    return f"<w:r>{w_rpr(font, sz, bold, italic, color, fill)}{''.join(inner)}</w:r>"


def code_run(text, size=8.5, bold=True, color="1A3355", fill="E3ECF8"):
    return run(f" {text} ", font="Courier New", size=size, bold=bold, color=color, fill=fill)


def para(runs_xml, space_before=30, space_after=40, line=230, align="left", left_indent=0, hanging=0,
         fill=None, left_border_color=None, bottom_border_color=None, page_break_before=False, keep_next=False):
    ppr = [f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line}" w:lineRule="auto"/>']
    if align != "left":
        ppr.append(f'<w:jc w:val="{align}"/>')
    if left_indent or hanging:
        ind = f'<w:ind w:left="{left_indent}"' + (f' w:hanging="{hanging}"' if hanging else "") + "/>"
        ppr.append(ind)
    if fill:
        ppr.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>')
    if left_border_color or bottom_border_color:
        b = ["<w:pBdr>"]
        if left_border_color:
            b.append(f'<w:left w:val="single" w:sz="24" w:space="8" w:color="{left_border_color}"/>')
        if bottom_border_color:
            b.append(f'<w:bottom w:val="single" w:sz="18" w:space="4" w:color="{bottom_border_color}"/>')
        b.append("</w:pBdr>")
        ppr.append("".join(b))
    if page_break_before:
        ppr.append("<w:pageBreakBefore/>")
    if keep_next:
        ppr.append("<w:keepNext/>")
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{''.join(runs_xml)}</w:p>"


def section_heading(num, title, page_break=False):
    return para(
        [
            run(f" {num} ", size=9.0, bold=True, color="FFFFFF", fill="2E548A"),
            run(f"  {title}", size=10.0, bold=True, color="1A3355"),
        ],
        space_before=90 if not page_break else 0,
        space_after=40,
        line=230,
        bottom_border_color="2E548A",
        page_break_before=page_break,
        keep_next=True,
    )


def bullet(runs_list, size=8.5, space_before=15, space_after=25, line=215):
    prefix = [run("• ", size=size, bold=True, color="2E548A")]
    return para(prefix + runs_list, space_before=space_before, space_after=space_after, line=line, left_indent=200, hanging=140)


def table_xml(col_widths_twips, rows_data, header_bg="2E548A"):
    total_w = sum(col_widths_twips)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths_twips)
    tbl_pr = f"""
    <w:tblPr>
      <w:tblW w:w="{total_w}" w:type="dxa"/>
      <w:tblBorders>
        <w:top w:val="single" w:sz="6" w:space="0" w:color="C5D2E6"/>
        <w:left w:val="single" w:sz="6" w:space="0" w:color="C5D2E6"/>
        <w:bottom w:val="single" w:sz="8" w:space="0" w:color="2E548A"/>
        <w:right w:val="single" w:sz="6" w:space="0" w:color="C5D2E6"/>
        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="D5DEEC"/>
        <w:insideV w:val="single" w:sz="4" w:space="0" w:color="D5DEEC"/>
      </w:tblBorders>
      <w:tblCellMar>
        <w:top w:w="45" w:type="dxa"/>
        <w:left w:w="80" w:type="dxa"/>
        <w:bottom w:w="45" w:type="dxa"/>
        <w:right w:w="80" w:type="dxa"/>
      </w:tblCellMar>
      <w:tblLayout w:type="fixed"/>
    </w:tblPr>
    <w:tblGrid>{grid}</w:tblGrid>
    """
    trs = []
    for r_idx, row in enumerate(rows_data):
        is_hdr = (r_idx == 0)
        tr_pr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_hdr else "") + "</w:trPr>"
        tcs = []
        bg = header_bg if is_hdr else ("F6F9FD" if r_idx % 2 == 0 else "FFFFFF")
        for c_idx, cell_paras in enumerate(row):
            w = col_widths_twips[c_idx]
            tc_pr = f'<w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/><w:vAlign w:val="top"/></w:tcPr>'
            if isinstance(cell_paras, str):
                cell_content = para(
                    [run(cell_paras, size=8.3 if not is_hdr else 8.5, bold=is_hdr, color="FFFFFF" if is_hdr else "222222")],
                    space_before=15, space_after=15, line=205
                )
            else:
                cell_content = "".join(cell_paras)
            tcs.append(f"<w:tc>{tc_pr}{cell_content}</w:tc>")
        trs.append(f"<w:tr>{tr_pr}{''.join(tcs)}</w:tr>")
    return f"<w:tbl>{tbl_pr}{''.join(trs)}</w:tbl>"


def build_docx(out_path: Path):
    # Page width A4 = 11906 twips; margins left=560, right=560 -> usable width = 10786 twips
    W = 10786
    body_elements = []

    # ==================== PAGE 1: CORE GUIDELINE v0 (1-PAGE SPEC) ====================
    # Header Banner
    banner = table_xml(
        [7686, 3100],
        [[
            [
                para([run("GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0", size=12.0, bold=True, color="FFFFFF")], space_before=20, space_after=15, line=220),
                para([run("Lab Ngày 20 · Hệ quy chiếu Road v2.0 & QCVN 41 · Áp dụng cho Pilot & Round 1 (Độc lập)", size=8.3, italic=True, color="DCE6F5")], space_before=0, space_after=20, line=200),
            ],
            [
                para([run("Phiên bản: v0 (Baseline)", size=8.3, bold=True, color="FFFFFF")], space_before=20, space_after=10, line=200, align="right"),
                para([run("Dữ liệu: 10 clip × 20 frame (1280×720)", size=8.0, color="DCE6F5")], space_before=0, space_after=20, line=200, align="right"),
            ],
        ]],
        header_bg="1A3355",
    )
    body_elements.append(banner)

    # Section 1: 5 Core Classes & Selection Rationale
    body_elements.append(section_heading("1", "PHẠM VI 5 LỚP NHÃN CHÍNH, HÌNH HỌC & LÝ DO CHỌN LỚP"))
    body_elements.append(para([
        run("Lý do chọn 5/9 lớp của Road v2.0: ", size=8.4, bold=True, color="1A3355"),
        run("Khảo sát thực tế 10 contact sheet (200 keyframe) cho thấy ", size=8.4),
        run("10/10 clip", size=8.4, bold=True),
        run(" đều có vùng mặt đường & bó vỉa/tường phân cách rõ (đặc biệt ", size=8.4),
        code_run("clip_04", size=8.0),
        run(" phố nhỏ vạch mờ bị xe máy che dày cần ", size=8.4),
        code_run("drivable", size=8.0),
        run(" + ", size=8.4),
        code_run("road_curb", size=8.0),
        run(" để định biên an toàn); ", size=8.4),
        run("9/10 clip", size=8.4, bold=True),
        run(" có vạch làn ", size=8.4),
        code_run("lane", size=8.0),
        run("; ", size=8.4),
        run("4/10 clip", size=8.4, bold=True),
        run(" có cụm đèn giao lộ ", size=8.4),
        code_run("traffic_light", size=8.0),
        run(" đổi màu theo thời gian; ", size=8.4),
        run("7/10 clip", size=8.4, bold=True),
        run(" có biển báo ", size=8.4),
        code_run("traffic_sign", size=8.0),
        run(". Tạm lược bỏ 4 lớp phụ (", size=8.4),
        code_run("stop_line, crosswalk, road_arrow, road_text", size=8.0, bold=False),
        run(") ở v0 để đảm bảo tốc độ 4–5 phút/clip và tập trung kiểm soát chất lượng Track.", size=8.4),
    ], space_before=25, space_after=35, line=205, fill="F0F5FC", left_border_color="2E548A"))

    class_rows = [
        ["Lớp nhãn (CVAT)", "Hình học & Quy tắc vẽ cốt lõi", "Thuộc tính bắt buộc (Attributes)", "Điều kiện gán & Ngưỡng tối thiểu"],
        [
            [para([code_run("lane", size=8.3), run("\nVạch kẻ làn", size=8.0, color="555555")], 10, 10, 195)],
            [para([run("Polyline", size=8.2, bold=True), run(" (từ gần → xa, đi đúng tâm vạch sơn, sai số ≤ 5 px). Vạch đứt cùng 1 làn nối thành ", size=8.2), run("1 polyline liên tục", size=8.2, bold=True), run(".", size=8.2)], 10, 10, 195)],
            [para([code_run("line_style", size=7.8), run(": solid | dashed | double\n", size=8.0), code_run("color", size=7.8), run(": white | yellow\n", size=8.0), code_run("occluded", size=7.8), run(": true / false", size=8.0)], 10, 10, 195)],
            [para([run("Nhìn rõ hướng tuyến ≥ 2 nét đứt hoặc đoạn dài ≥ 30 px. Không gán vạch cũ đã cạo đen (clip_09).", size=8.1)], 10, 10, 195)],
        ],
        [
            [para([code_run("road_curb", size=8.3), run("\nBó vỉa / Mép cứng", size=8.0, color="555555")], 10, 10, 195)],
            [para([run("Polyline", size=8.2, bold=True), run(" (từ gần → xa, bám sát ", size=8.2), run("chân bó vỉa nơi tiếp giáp mặt nhựa", size=8.2, bold=True), run(", không vẽ lên đỉnh vỉa hè).", size=8.2)], 10, 10, 195)],
            [para([code_run("curb_type", size=7.8), run(": sidewalk | median | barrier\n", size=8.0), code_run("side", size=7.8), run(": left | right\n", size=8.0), code_run("occluded", size=7.8), run(": true / false", size=8.0)], 10, 10, 195)],
            [para([run("Gồm bó vỉa hè, mép dải phân cách cứng/đỏ-trắng, đảo dẫn hướng, chân rào chắn cứng/tường hầm.", size=8.1)], 10, 10, 195)],
        ],
        [
            [para([code_run("drivable", size=8.3), run("\nVùng xe chạy", size=8.0, color="555555")], 10, 10, 195)],
            [para([run("Polygon", size=8.2, bold=True), run(" bao mặt đường xe ego đi được; ", size=8.2), run("lách sát đáy bánh xe/chân người", size=8.2, bold=True), run(" cản phía trước, chặn trên capo.", size=8.2)], 10, 10, 195)],
            [para([code_run("surface", size=7.8), run(": normal | wet_glare | construction", size=8.0)], 10, 10, 195)],
            [para([run("1 polygon chính/frame. Không trùm lên vỉa hè, đảo cứng, thân xe phía trước hoặc thanh chữ GPS.", size=8.1)], 10, 10, 195)],
        ],
        [
            [para([code_run("traffic_light", size=8.3), run("\nĐèn tín hiệu", size=8.0, color="555555")], 10, 10, 195)],
            [para([run("Box 2D", size=8.2, bold=True), run(" ôm khít vỏ hộp đèn (bỏ cột/cần vươn). Mỗi hộp đèn riêng là 1 Track độc lập.", size=8.2)], 10, 10, 195)],
            [para([code_run("color", size=7.8), run(": red | yellow | green | off_unknown\n", size=8.0), code_run("relevance", size=7.8), run(": ego_relevant | other_dir\n", size=8.0), code_run("occluded", size=7.8), run(": true / false", size=8.0)], 10, 10, 195)],
            [para([run("Cạnh ngắn ≥ 10 px. Không gán đèn đường, đèn hậu xe, hoặc bảng LED đếm giây tách rời.", size=8.1)], 10, 10, 195)],
        ],
        [
            [para([code_run("traffic_sign", size=8.3), run("\nBiển báo đường bộ", size=8.0, color="555555")], 10, 10, 195)],
            [para([run("Box 2D", size=8.2, bold=True), run(" ôm khít mặt biển chính (không gộp cột). Gồm cả biển trên giá long môn & biển tạm công trường.", size=8.2)], 10, 10, 195)],
            [para([code_run("sign_group", size=7.8), run(": prohibitory | warning | mandatory | guide_info | unknown\n", size=8.0), code_run("occluded", size=7.8), run(": true / false", size=8.0)], 10, 10, 195)],
            [para([run("Cạnh ngắn ≥ 12 px, thấy mặt trước/nghiêng đọc được hình dạng. Loại trừ biển quảng cáo cửa hàng.", size=8.1)], 10, 10, 195)],
        ],
    ]
    body_elements.append(table_xml([1580, 3300, 3050, 2856], class_rows))

    # Section 2: 5 Core Video Rules
    body_elements.append(section_heading("2", "5 QUY TẮC GÁN NHÃN CHUỖI VIDEO BẮT BUỘC (TRACK & TEMPORAL RULES)"))
    rules = [
        ("1. Giữ nguyên 1 Track ID (QCV-21): ", "Luôn dùng chế độ Track trên CVAT (cấm dùng Shape lẻ từng frame). Mỗi phần tử đường thực tế giữ đúng 1 ID duy nhất từ lúc vào đến lúc rời cảnh; tuyệt đối không gộp 2 biển/2 đèn vào 1 ID."),
        ("2. Xử lý khi bị xe máy / ô tô che khuất (Occlusion): ", "Bị che một phần (≥ 15% diện tích hộp hoặc ≥ 20% chiều dài vạch) → giữ nguyên ID, bật cờ occluded = true và nội suy mượt qua vùng bị che. Nếu bị che kín 100% trong ≤ 5 keyframe liên tiếp (≤ 2.5s) rồi hiện lại đúng quỹ đạo → giữ nguyên Track ID cũ; nếu mất dấu > 5 frame hoặc không chắc cùng 1 vật → đóng track cũ, mở ID mới và ghi vào edge_cases.csv."),
        ("3. Khi nào đóng (kết thúc) Track (QCV-24): ", "Bật outside = 1 (phím O trên CVAT) ngay tại frame đầu tiên vật trôi hoàn toàn khỏi khung hình hoặc ở xa dưới ngưỡng kích thước tối thiểu (< 10 px đèn, < 12 px biển). Không để nhãn dính ở mép ảnh."),
        ("4. Khi nào mở Track mới: ", "Mở tại frame đầu tiên vật đi vào hình và đạt ngưỡng nhìn rõ. Với lane và road_curb bị ngã tư cắt đứt hoàn toàn: đóng track đoạn trước giao lộ và mở Track ID mới cho đoạn bắt đầu sau giao lộ."),
        ("5. Đổi thuộc tính theo thời gian & Chống Flicker (QCV-22, QCV-23): ", "Thuộc tính tĩnh (line_style, color vạch, curb_type, sign_group) cố định suốt Track. Thuộc tính động (color đèn, occluded) chỉ đổi đúng tại frame thay đổi thật ngoài đời (VD clip_01: f01–f07 là red, từ f08 đổi sang green), cấm nhảy qua lại giữa 2 frame liền kề. Đặt keyframe mỗi 4–5 frame để CVAT nội suy mượt, tránh đường vẽ giật > 10 px."),
    ]
    for title_r, desc_r in rules:
        body_elements.append(bullet([run(title_r, size=8.2, bold=True, color="1A3355"), run(desc_r, size=8.2)], size=8.2, space_before=10, space_after=15, line=198))

    # Section 3 & 4 side-by-side table on Page 1 to keep Page 1 compact & complete!
    body_elements.append(section_heading("3", "VÙNG KHÔNG GÁN (IGNORE ZONES) & DANH SÁCH CA CHƯA RÕ BAN ĐẦU (PILOT LOG)"))
    bottom_split = table_xml(
        [5393, 5393],
        [
            ["Vùng Không Gán & Đối tượng Loại trừ (Cấm vẽ đè)", "5 Ca Chưa Rõ Ban Đầu (Theo dõi & Ghi Edge-Case ở Round 1)"],
            [
                [
                    para([run("• Phương tiện & người: ", size=8.1, bold=True, color="C83538"), run("KHÔNG gán ô tô, xe máy, xe tải, xe buýt, xe đạp, người đi bộ (chỉ dùng làm tác nhân gây occluded / cắt biên drivable).", size=8.1)], 8, 12, 192),
                    para([run("• Nội thất & kính xe ego: ", size=8.1, bold=True, color="C83538"), run("Nắp capo, cột chữ A, gạt mưa đáy ảnh (clip_07, 08, 10), bóng phản chiếu taplo/chữ ngược trên kính (clip_10).", size=8.1)], 8, 12, 192),
                    para([run("• Chữ OSD / Logo / GPS: ", size=8.1, bold=True, color="C83538"), run("Thanh tọa độ GPS, tốc độ, ngày giờ đáy ảnh (clip_08), thanh mờ đỉnh ảnh & logo góc phải trên (clip_06, 07, 09).", size=8.1)], 8, 12, 192),
                    para([run("• Vật dễ nhầm: ", size=8.1, bold=True, color="C83538"), run("Bảng hiệu cửa hàng, biển chỉ dẫn ngân hàng (\"Agribank 50m\" clip_05), băng rôn đỏ (clip_02), vạch cũ cạo đen (clip_09).", size=8.1)], 8, 10, 192),
                ],
                [
                    para([code_run("EC-01 (clip_01)", size=7.8), run(": Đèn LED đếm ngược sát hộp đèn đỏ/xanh ban đêm → tạm không gán riêng, kiểm tra có cần thuộc tính phụ ở v1?", size=8.1)], 8, 12, 192),
                    para([code_run("EC-02 (clip_03 f04)", size=7.8), run(": Frame chuyển cảnh mờ chồng hình (ghosting) của video gốc → giữ nội suy xuyên qua hay cắt Track?", size=8.1)], 8, 12, 192),
                    para([code_run("EC-03 (clip_04)", size=7.8), run(": Vạch vàng đứt rất mờ trên đường ướt + xe máy che > 70% → ngưỡng độ mờ tối thiểu để vẫn vẽ lane?", size=8.1)], 8, 12, 192),
                    para([code_run("EC-04 (clip_08)", size=7.8), run(": Vạch tim đường kép (1 liền + 1 đứt) → gộp 1 polyline double hay tách 2 polyline riêng?", size=8.1)], 8, 12, 192),
                    para([code_run("EC-05 (clip_09)", size=7.8), run(": Biển công trường tạm (ROAD CLOSED/DETOUR) đặt thấp trên rào chắn → thống nhất gán warning hay loại trừ?", size=8.1)], 8, 10, 192),
                ],
            ],
        ],
        header_bg="1A3355",
    )
    body_elements.append(bottom_split)

    # ==================== PAGE 2: DETAILED ANNOTATOR PLAYBOOK ====================
    body_elements.append(section_heading("PHỤ LỤC", "HƯỚNG DẪN CHI TIẾT CHO ANNOTATOR TRÊN CVAT (CÁCH VẼ & XỬ LÝ TÌNH HUỐNG)", page_break=True))

    body_elements.append(para([
        run("Mục tiêu cho Annotator ở Round 1: ", size=8.8, bold=True, color="1A3355"),
        run("Làm ", size=8.8),
        run("2 Overlap clip trước (clip_01 và clip_04/clip_03)", size=8.8, bold=True, color="C83538"),
        run(" trên Task CVAT cá nhân của mình (tuyệt đối không trao đổi hoặc xem bài nhau), sau đó mới làm các clip riêng. Không giữ nguyên 100% nhãn máy (pre-label) mà phải kiểm từng frame!", size=8.8),
    ], space_before=20, space_after=45, line=210, fill="FDF3F3", left_border_color="C83538"))

    # Detailed step-by-step per class
    body_elements.append(para([run("A. Chi tiết thao tác vẽ từng lớp để khớp đồng thuận (IoU ≥ 0.5 & Độ lệch vạch ≤ 5 px)", size=9.3, bold=True, color="1A3355")], 30, 30, 215, keep_next=True))

    detail_rows = [
        ["Lớp", "Thao tác chuẩn từng bước trên CVAT", "Lỗi sai phổ biến làm tụt điểm F1 / Kappa (Cần tránh)"],
        [
            [para([code_run("lane", size=8.3)], 10, 10, 200)],
            [
                para([run("1. Chọn công cụ ", size=8.2), run("Polyline → Track", size=8.2, bold=True), run(".\n2. Đặt điểm #1 ở vị trí gần xe nhất (ngay trên nắp capo/vùng rõ), chấm dọc chính giữa vạch sơn hướng về phía xa (nhấn Shift+Click hoặc Click xong nhấn N để kết thúc).\n3. Với đường thẳng: chỉ cần 2–3 điểm; đường cong (clip_08, 09): đặt 5–8 điểm ôm mượt độ cong.\n4. Với vạch đứt: kéo 1 đường xuyên tâm tất cả các đoạn sơn trắng/vàng của làn đó.", size=8.2)], 10, 10, 200)
            ],
            [
                para([run("• Vẽ mỗi nét đứt ngắn thành 1 polyline riêng → gây sai số lượng nhãn & loạn Track ID.\n• Vẽ mép trái/phải vạch thay vì tâm vạch → lệch > 5 px với người khác.\n• Kéo polyline xuyên đè lên thân ô tô chắn phía trước khi vạch đã khuất hoàn toàn dưới gầm xe ego.", size=8.2)], 10, 10, 200)
            ],
        ],
        [
            [para([code_run("road_curb", size=8.3)], 10, 10, 200)],
            [
                para([run("1. Chọn ", size=8.2), run("Polyline → Track", size=8.2, bold=True), run(".\n2. Đặt các nút đúng tại ", size=8.2), run("mép dưới cùng của bó vỉa", size=8.2, bold=True), run(" (nơi bê tông/sơn đỏ-trắng chạm mặt đường nhựa).\n3. Gán đúng ", size=8.2), code_run("side=left", size=7.8), run(" hoặc ", size=8.2), code_run("side=right", size=7.8), run(" theo vị trí bó vỉa so với làn xe ego đang chạy.", size=8.2)], 10, 10, 200)
            ],
            [
                para([run("• Đặt đường vẽ lên mặt trên của vỉa hè (lệch 10–25 px so với người vẽ dưới chân vỉa).\n• Quên gán mép dải phân cách cứng ở giữa đường (median) tại clip_02, clip_03, clip_07, clip_10.", size=8.2)], 10, 10, 200)
            ],
        ],
        [
            [para([code_run("drivable", size=8.3)], 10, 10, 200)],
            [
                para([run("1. Chọn ", size=8.2), run("Polygon → Track", size=8.2, bold=True), run(".\n2. Viền trái/phải của polygon phải ", size=8.2), run("khớp sát vào đường road_curb hoặc biên mặt nhựa", size=8.2, bold=True), run(".\n3. Khi gặp đuôi ô tô/xe máy phía trước (VD xe Xanh SM ở clip_01, đoàn xe clip_03, 04): đi đường viền cắt ngang sát điểm bánh xe chạm đất và gầm cản sau, vòng qua xe để bao phần mặt đường nhựa nhìn thấy hai bên hông xe.", size=8.2)], 10, 10, 200)
            ],
            [
                para([run("• Vẽ 1 hình thang lớn trùm đè lên cả thân ô tô/xe máy phía trước → giảm mạnh IoU.\n• Kéo đáy polygon phủ lên nắp capo, gạt mưa hoặc dải chữ thông số GPS (vi phạm vùng không gán).", size=8.2)], 10, 10, 200)
            ],
        ],
        [
            [para([code_run("traffic_light", size=8.3), run("\n& ", size=8.0), code_run("traffic_sign", size=8.3)], 10, 10, 200)],
            [
                para([run("1. Chọn ", size=8.2), run("Rectangle (Box) → Track", size=8.2, bold=True), run(".\n2. Tạo Track tại frame đầu tiên vật ≥ 10 px (đèn) hoặc ≥ 12 px (biển); nhảy tới frame #05, #10, #15, #20 chỉnh lại vị trí/kích thước box để CVAT tự nội suy các frame giữa.\n3. Duyệt lại từng frame bằng phím ", size=8.2), code_run("F", size=7.8), run(" (tiến) / ", size=8.2), code_run("D", size=7.8), run(" (lùi) để kiểm tra thời điểm đổi màu đèn và thời điểm vật ra khỏi hình (nhấn ", size=8.2), code_run("O", size=7.8), run(" bật outside).", size=8.2)], 10, 10, 200)
            ],
            [
                para([run("• Gán nhầm biển quảng cáo (\"Agribank 50m\", \"Klever Fruit\" ở clip_05, biển cửa hàng clip_04) thành traffic_sign.\n• Quên chuyển color đèn từ red sang green ở frame #08 của clip_01, hoặc bấm nhầm làm màu nhảy qua lại.\n• Ôm cả cột sắt dài vào trong bounding box.", size=8.2)], 10, 10, 200)
            ],
        ],
    ]
    body_elements.append(table_xml([1580, 5000, 4206], detail_rows))

    # Section B on Page 2: Clip-by-Clip Cheat Sheet for the 10 clips!
    body_elements.append(para([run("B. Bảng lưu ý nhanh theo từng Clip thực tế của nhóm (Tra cứu trước khi gán)", size=9.3, bold=True, color="1A3355")], 75, 25, 215, keep_next=True))

    clip_notes = [
        ["Clip", "Bối cảnh chính", "Điểm nóng cần chú ý khi gán trên CVAT"],
        ["clip_01 (Overlap)", "Giao lộ Hà Nội ban đêm", "Đèn chính đổi red (#01–#07) → green (#08–#20); lách drivable quanh xe Xanh SM & xe máy phải; lưu ý đèn đếm ngược (EC-01)."],
        ["clip_02", "Phố Hà Nội ban ngày", "Bó vỉa median trái + vỉa phải rõ; xe trắng đỗ lề phải + người đi bộ che một phần curb phải (#06–#20); bỏ qua băng rôn đỏ treo cột."],
        ["clip_03", "Đường nhiều làn đông xe", "Bó vỉa đỏ-trắng trái; vạch đứt giữa bị xe che từng đoạn (bật occluded); frame #04 bị mờ chuyển cảnh (EC-02); đèn đỏ xa cuối clip."],
        ["clip_04 (Gợi ý Overlap 2)", "Phố nhỏ Hà Nội ướt, đông xe máy", "Vạch vàng đứt giữa đường rất mờ + xe máy đè liên tục (EC-03); cực nhiều biển hiệu cửa hàng hai bên (cấm gán nhầm); biển tròn xanh cuối clip."],
        ["clip_05", "Trục đô thị nắng + bóng cây", "Bỏ qua biển chỉ dẫn thương mại \"Agribank 50m\" (#01–#03) & bảng tím Klever Fruit; chú ý biển giao thông thật ở nửa sau clip (#15–#20)."],
        ["clip_06", "Ngã tư lớn nhiều cụm đèn", "Tách riêng từng hộp đèn xanh (ego_relevant vs other_dir); ngắt Track lane/curb trước ngã tư và mở ID mới cho đoạn sau ngã tư; né logo góc phải trên."],
        ["clip_07", "Cao tốc có xe đầu kéo trái", "Xe tải dài che vạch biên trái (bật occluded); né gạt mưa đáy ảnh & dải chữ mờ đỉnh ảnh + logo góc phải; biển chỉ dẫn cao tốc (guide_info) từ #15."],
        ["clip_08", "Đường ngoại ô cong (UK)", "Cấm vẽ đè thanh chữ GPS/tốc độ đáy ảnh & cột A trái; vạch tim đường đôi liền-đứt (EC-04); đặt thêm điểm polyline ở khúc cua #13–#20."],
        ["clip_09", "Phân làn rào chắn công trường", "Không gán vạch cũ đã cạo đen bóng; chân rào chắn cứng gán road_curb (barrier); đèn vàng công trường & biển tạm ROAD CLOSED/DETOUR (EC-05)."],
        ["clip_10", "Hầm / gầm cầu cạn ban đêm", "Bỏ qua toàn bộ bóng phản chiếu taplo & chữ ngược trên kính chắn gió; gán chân tường chắn hai bên (road_curb) + lane + drivable."],
    ]
    body_elements.append(table_xml([1650, 2450, 6686], clip_notes))

    # Section C on Page 2: Quick CVAT Shortcuts & Export Rule
    body_elements.append(para([
        run("C. Phím tắt CVAT & Quy chuẩn Xuất file nộp Bước 3–4: ", size=8.6, bold=True, color="1A3355"),
        code_run("N", size=8.0), run(" tạo mới / chốt vẽ · ", size=8.3),
        code_run("F / D", size=8.0), run(" tiến / lùi 1 frame · ", size=8.3),
        code_run("K", size=8.0), run(" bật/tắt Keyframe · ", size=8.3),
        code_run("O", size=8.0), run(" bật/tắt Outside (đóng track) · ", size=8.3),
        code_run("Ctrl+S", size=8.0), run(" lưu job. Sau khi kiểm xong toàn bộ 20 frame, chọn ", size=8.3),
        run("Menu → Export job dataset → Định dạng: CVAT for video 1.1", size=8.3, bold=True, color="C83538"),
        run(" và đặt tên đúng mẫu ", size=8.3),
        code_run("<tenNhom>_<clip>_<nguoiGan>.xml", size=8.0),
        run(" (ví dụ: ", size=8.3),
        code_run("teamA_c01_ann1.xml", size=8.0),
        run("). Riêng ảnh chụp đưa lên Google Form / Slide bắt buộc làm mờ biển số xe, mặt người và dải tọa độ GPS (mã QCD-26).", size=8.3),
    ], space_before=55, space_after=10, line=205, fill="EFF7F2", left_border_color="2F8F5B"))

    # Section properties (A4 portrait, compact margins)
    sect_pr = """
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="520" w:right="560" w:bottom="520" w:left="560" w:header="300" w:footer="300" w:gutter="0"/>
    </w:sectPr>
    """

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {''.join(body_elements)}
    {sect_pr}
  </w:body>
</w:document>"""

    content_types_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

    rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    doc_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/>
        <w:sz w:val="18"/>
        <w:szCs w:val="18"/>
        <w:lang w:val="vi-VN"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
</w:styles>"""

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("word/_rels/document.xml.rels", doc_rels_xml)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/document.xml", document_xml)


def build_cvat_labels_json(out_path: Path):
    labels = [
        {
            "name": "lane",
            "color": "#00e5ff",
            "type": "polyline",
            "attributes": [
                {"name": "line_style", "input_type": "select", "mutable": False, "values": ["solid", "dashed", "double"], "default_value": "dashed"},
                {"name": "color", "input_type": "select", "mutable": False, "values": ["white", "yellow"], "default_value": "white"},
                {"name": "occluded", "input_type": "checkbox", "mutable": True, "values": ["false"], "default_value": "false"},
            ],
        },
        {
            "name": "road_curb",
            "color": "#ff9100",
            "type": "polyline",
            "attributes": [
                {"name": "curb_type", "input_type": "select", "mutable": False, "values": ["sidewalk", "median", "barrier"], "default_value": "sidewalk"},
                {"name": "side", "input_type": "select", "mutable": False, "values": ["left", "right"], "default_value": "right"},
                {"name": "occluded", "input_type": "checkbox", "mutable": True, "values": ["false"], "default_value": "false"},
            ],
        },
        {
            "name": "drivable",
            "color": "#00c853",
            "type": "polygon",
            "attributes": [
                {"name": "surface", "input_type": "select", "mutable": False, "values": ["normal", "wet_glare", "construction"], "default_value": "normal"},
            ],
        },
        {
            "name": "traffic_light",
            "color": "#ff1744",
            "type": "rectangle",
            "attributes": [
                {"name": "color", "input_type": "select", "mutable": True, "values": ["red", "yellow", "green", "off_unknown"], "default_value": "red"},
                {"name": "relevance", "input_type": "select", "mutable": False, "values": ["ego_relevant", "other_dir"], "default_value": "ego_relevant"},
                {"name": "occluded", "input_type": "checkbox", "mutable": True, "values": ["false"], "default_value": "false"},
            ],
        },
        {
            "name": "traffic_sign",
            "color": "#ffd600",
            "type": "rectangle",
            "attributes": [
                {"name": "sign_group", "input_type": "select", "mutable": False, "values": ["prohibitory", "warning", "mandatory", "guide_info", "unknown"], "default_value": "guide_info"},
                {"name": "occluded", "input_type": "checkbox", "mutable": True, "values": ["false"], "default_value": "false"},
            ],
        },
    ]
    out_path.write_text(json.dumps(labels, indent=2, ensure_ascii=False), encoding="utf-8")


def build_markdown(out_path: Path):
    md = """# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0 (BASELINE)

- **Bài thực hành:** Lab Ngày 20 · Xưởng nhãn video Road/SVM (Hệ quy chiếu Road v2.0 & QCVN 41)
- **Quy mô dữ liệu:** 10 clip × 20 keyframe = **200 frame** (`1280×720`), gán mọi frame trên CVAT ở chế độ **Track**.
- **Cấu trúc tài liệu:** Phần 1–3 là quy chuẩn cốt lõi 1 trang (Core Spec v0); Phụ lục A–C là hướng dẫn chi tiết thao tác trên CVAT cho Annotator.

---

## 1. Phạm vi 5 Lớp nhãn chính, Hình học & Lý do chọn lớp

**Lý do chọn 5/9 lớp của Road v2.0:** Khảo sát thực tế 10 contact sheet (`200` frame) cho thấy:
- **10/10 clip** đều xuất hiện mặt đường lưu thông và mép giới hạn cứng (đặc biệt `clip_04` phố nhỏ Hà Nội vạch mờ bị xe máy che dày đặc, cần `drivable` + `road_curb` để xác định biên an toàn).
- **9/10 clip** có vạch phân làn rõ (`lane`), bao gồm cả vạch đứt bị xe che khuất và vạch đôi ở khúc cua.
- **4/10 clip** có giao lộ điều khiển bằng đèn tín hiệu (`traffic_light`), trong đó `clip_01` có pha chuyển màu thực tế theo thời gian.
- **7/10 clip** có biển báo đường bộ (`traffic_sign`) theo QCVN 41 / biển chỉ dẫn cao tốc / biển công trường.
- Tạm lược bỏ 4 lớp phụ (`stop_line`, `crosswalk`, `road_arrow`, `road_text`) ở phiên bản `v0` để đảm bảo tiến độ 4–5 phút/clip trong Round 1 và tập trung kiểm soát chất lượng Track.

| Lớp nhãn (CVAT) | Hình học & Quy tắc vẽ cốt lõi | Thuộc tính bắt buộc (Attributes) | Điều kiện gán & Ngưỡng tối thiểu |
| :--- | :--- | :--- | :--- |
| `lane` *(Vạch kẻ làn)* | **Polyline** (vẽ từ gần → xa, đi đúng **tâm vạch sơn**, sai số cho phép `≤ 5 px`). Vạch đứt cùng 1 làn nối thành **1 polyline liên tục**. | `line_style`: `solid` \| `dashed` \| `double`<br>`color`: `white` \| `yellow`<br>`occluded`: `true` / `false` | Nhìn rõ hướng tuyến ≥ 2 nét đứt hoặc đoạn dài `≥ 30 px`. Không gán vạch cũ đã cạo đen (`clip_09`). |
| `road_curb` *(Bó vỉa / Mép cứng)* | **Polyline** (vẽ từ gần → xa, bám sát **chân bó vỉa nơi tiếp giáp mặt nhựa**, không vẽ lên đỉnh vỉa hè). | `curb_type`: `sidewalk` \| `median` \| `barrier`<br>`side`: `left` \| `right`<br>`occluded`: `true` / `false` | Gồm bó vỉa hè, mép dải phân cách cứng/đỏ-trắng, đảo dẫn hướng, chân rào chắn cứng/tường hầm. |
| `drivable` *(Vùng xe chạy)* | **Polygon** bao mặt đường xe ego đi được; **lách sát đáy bánh xe / bàn chân** vật cản phía trước, chặn biên dưới ngay trên nắp capo. | `surface`: `normal` \| `wet_glare` \| `construction` | 1 polygon chính/frame. Không trùm lên vỉa hè, đảo cứng, thân xe phía trước hoặc thanh chữ GPS. |
| `traffic_light` *(Đèn tín hiệu)* | **Box 2D** ôm khít vỏ hộp đèn (bỏ cột/cần vươn). Mỗi hộp đèn riêng là 1 Track độc lập. | `color` *(mutable)*: `red` \| `yellow` \| `green` \| `off_unknown`<br>`relevance`: `ego_relevant` \| `other_dir`<br>`occluded`: `true` / `false` | Cạnh ngắn `≥ 10 px`. Không gán đèn đường, đèn hậu xe, hoặc bảng LED đếm giây tách rời. |
| `traffic_sign` *(Biển báo đường bộ)* | **Box 2D** ôm khít mặt biển chính (không gộp cột). Gồm cả biển trên giá long môn & biển tạm công trường. | `sign_group`: `prohibitory` \| `warning` \| `mandatory` \| `guide_info` \| `unknown`<br>`occluded`: `true` / `false` | Cạnh ngắn `≥ 12 px`, thấy mặt trước/nghiêng đọc được hình dạng. Loại trừ biển quảng cáo cửa hàng. |

---

## 2. Năm (05) Quy tắc Gán nhãn Chuỗi Video Bắt buộc (Track & Temporal Rules)

1. **Giữ nguyên 1 Track ID (`QCV-21`):** Luôn dùng chế độ **Track** trên CVAT (cấm dùng `Shape` lẻ từng frame). Mỗi phần tử đường thực tế giữ đúng **1 ID duy nhất** từ lúc vào đến lúc rời cảnh; không gộp 2 biển hoặc 2 đèn vào chung 1 ID.
2. **Xử lý khi bị xe máy / ô tô che khuất (`Occlusion`):**
   - Bị che một phần (`≥ 15%` diện tích hộp hoặc `≥ 20%` chiều dài vạch) → giữ nguyên ID, bật cờ `occluded = true` và nội suy mượt qua vùng bị che.
   - Bị che kín 100% tạm thời trong **≤ 5 keyframe liên tiếp** (`≤ 2.5s`) rồi hiện lại đúng quỹ đạo cũ → **giữ nguyên Track ID cũ**.
   - Nếu mất dấu `> 5` frame hoặc không chắc chắn cùng 1 vật → đóng track cũ (`outside = 1`), mở Track ID mới khi hiện lại và **ghi vào `edge_cases.csv`**.
3. **Khi nào đóng (kết thúc) Track (`QCV-24`):** Bật `outside = 1` (phím `O` trên CVAT) ngay tại frame đầu tiên vật trôi hoàn toàn khỏi khung hình hoặc ở xa dưới ngưỡng kích thước tối thiểu (`< 10 px` đèn, `< 12 px` biển). Không để hộp/đường vẽ dính chết ở rìa ảnh.
4. **Khi nào mở Track mới:** Mở tại frame đầu tiên vật đi vào hình và đạt ngưỡng nhìn rõ. Với `lane` và `road_curb` bị ngã tư cắt đứt hoàn toàn: đóng track đoạn trước giao lộ và mở Track ID mới cho đoạn bắt đầu ở phía sau giao lộ (`clip_06`, `clip_09`).
5. **Đổi thuộc tính theo thời gian & Chống Flicker (`QCV-22`, `QCV-23`):** Thuộc tính tĩnh (`line_style`, `color` vạch, `curb_type`, `sign_group`) giữ cố định suốt vòng đời Track. Thuộc tính động (`color` đèn, `occluded`) **chỉ đổi đúng tại frame thay đổi thật ngoài đời** (VD `clip_01`: `f01–f07` là `red`, đúng từ `f08` đổi sang `green`), cấm để thuộc tính nhảy qua lại giữa 2 frame liền kề. Đặt keyframe mỗi 4–5 frame để CVAT tự nội suy mượt, tránh hình vẽ giật `> 10 px`.

---

## 3. Vùng Không Gán (Ignore Zones) & Ca Chưa Rõ Ban Đầu (Pilot Log)

### 3.1. Vùng không gán & Đối tượng loại trừ
- **Phương tiện & người tham gia giao thông:** Tuyệt đối **KHÔNG gán** ô tô, xe máy, xe tải, xe buýt, xe đạp, người đi bộ.
- **Nội thất & kính xe ego:** Nắp capo, cột chữ A bên trái, gạt mưa sát đáy ảnh (`clip_07, 08, 10`), bóng phản chiếu taplo và chữ ngược trên kính chắn gió (`clip_10`).
- **Chữ OSD / Logo / Tọa độ GPS:** Thanh tọa độ GPS, tốc độ, ngày giờ đáy ảnh (`clip_08`), thanh thông tin mờ đỉnh ảnh & logo góc phải trên (`clip_06, 07, 09`).
- **Vật dễ nhầm ven đường & mặt đường:** Biển hiệu cửa hàng (`clip_04`), biển chỉ dẫn thương mại (*"Agribank 50m"*, *"Klever Fruit"* ở `clip_05`), băng rôn đỏ treo cột điện (`clip_02`), vạch sơn cũ đã cạo đen bóng (`clip_09`).

### 3.2. Năm (05) ca chưa rõ ban đầu (Theo dõi ở Pilot & Round 1 để đưa vào `edge_cases.csv`)
- **EC-01 (`clip_01`):** Đèn LED đếm ngược số giây nằm sát hộp đèn tín hiệu đêm — tạm không gán riêng ở v0, ghi nhận xem có cần thêm quy tắc gộp/tách ở v1.
- **EC-02 (`clip_03` f04):** Frame chuyển cảnh mờ chồng hình (*crossfade ghosting*) từ video gốc — giữ nội suy xuyên qua hay cắt Track tại f03 và mở mới ở f05?
- **EC-03 (`clip_04`):** Vạch vàng đứt giữa đường rất mờ trên mặt nhựa ướt + xe máy che `> 70%` — ngưỡng độ rõ tối thiểu để vẫn vẽ `lane`?
- **EC-04 (`clip_08`):** Vạch tim đường kép (1 nét liền + 1 nét đứt song song) — gộp thành 1 polyline `double` hay tách 2 polyline riêng?
- **EC-05 (`clip_09`):** Biển công trường tạm (`ROAD CLOSED / DETOUR`) đặt thấp trên rào chắn — thống nhất gán `traffic_sign` (`warning`) hay loại trừ?

---

## Phụ lục cho Annotator: Lưu ý thực chiến theo từng Clip & Xuất file CVAT

| Clip | Bối cảnh chính | Lưu ý thực chiến trên CVAT |
| :--- | :--- | :--- |
| `clip_01` *(Overlap 1)* | Giao lộ Hà Nội ban đêm | Đèn chính đổi `red` (`#01–#07`) → `green` (`#08–#20`); cắt `drivable` lách quanh xe Xanh SM & xe máy phải; lưu ý đèn đếm ngược (`EC-01`). |
| `clip_02` | Phố Hà Nội ban ngày | Bó vỉa `median` trái + `sidewalk` phải rõ; xe trắng đỗ sát lề phải + người đi bộ che một phần curb phải (`#06–#20`); bỏ qua băng rôn đỏ. |
| `clip_03` | Đường nhiều làn đông xe | Bó vỉa đỏ-trắng trái; vạch đứt giữa bị xe che từng đoạn (bật `occluded`); frame `#04` mờ chuyển cảnh (`EC-02`); dàn đèn đỏ xa cuối clip. |
| `clip_04` *(Gợi ý Overlap 2)* | Phố nhỏ ướt, đông xe máy | Vạch vàng đứt giữa rất mờ + xe máy đè liên tục (`EC-03`); rất nhiều biển hiệu cửa hàng hai bên (cấm gán nhầm); biển tròn xanh cuối clip. |
| `clip_05` | Trục đô thị nắng + bóng cây | Bỏ qua biển thương mại *"Agribank 50m"* (`#01–#03`) & bảng tím *Klever Fruit*; chú ý biển giao thông thật ở nửa sau clip (`#15–#20`). |
| `clip_06` | Ngã tư lớn nhiều cụm đèn | Tách riêng từng hộp đèn xanh (`ego_relevant` vs `other_dir`); đóng Track `lane`/`road_curb` trước ngã tư, mở ID mới sau ngã tư; né logo góc trên. |
| `clip_07` | Cao tốc có xe đầu kéo trái | Xe tải dài che vạch biên trái (bật `occluded`); né gạt mưa đáy ảnh & dải chữ mờ đỉnh ảnh + logo góc phải; biển cao tốc (`guide_info`) từ `#15`. |
| `clip_08` | Đường ngoại ô cong (UK) | Cấm vẽ đè thanh chữ GPS/tốc độ đáy ảnh & cột A trái; vạch đôi liền-đứt (`EC-04`); đặt 5–8 điểm polyline ôm mượt khúc cua `#13–#20`. |
| `clip_09` | Phân làn rào chắn công trường | Không gán vạch cũ đã cạo đen; chân rào chắn cứng gán `road_curb` (`barrier`); đèn vàng công trường & biển tạm `ROAD CLOSED/DETOUR` (`EC-05`). |
| `clip_10` | Hầm / gầm cầu cạn ban đêm | Bỏ qua toàn bộ bóng phản chiếu taplo & chữ ngược trên kính lái; gán chân tường chắn hai bên (`road_curb`) + `lane` + `drivable`. |

- **Xuất file nộp:** Chọn `Menu → Export job dataset → CVAT for video 1.1`, đặt tên `<tenNhom>_<clip>_<nguoiGan>.xml` (VD: `teamA_c01_ann1.xml`).
- **Bảo mật & Quyền riêng tư (`QCD-26`):** Mọi ảnh chụp frame đưa lên Google Form, Sheet chung hoặc Slide bắt buộc làm mờ biển số xe, khuôn mặt người và dải tọa độ GPS.
"""
    out_path.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    docx_p = BASE_DIR / "guideline_v0.docx"
    md_p = BASE_DIR / "guideline_v0.md"
    json_p = BASE_DIR / "cvat_labels_v0.json"
    build_docx(docx_p)
    build_markdown(md_p)
    build_cvat_labels_json(json_p)
    print("Generated:", docx_p, md_p, json_p)
