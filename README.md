# Lab Ngày 20: Xưởng Nhãn Video Road / SVM

- **Chương trình**: AI20K K5 · L2–L3 · Ngày 20
- **Thành viên nhóm**: Vinh (Lead / Guideline Owner → QA), Ánh (Reviewer / Pre-label → Annotator), Việt (Annotator 1 → Guideline Owner), Bằng (Annotator 2 → Slide), Tâm (Annotator 3 → Slide)
- **Hệ phân loại chuẩn**: Guideline Road v2.0 & QCVN 41 (`lane`, `road_curb`, `drivable`, `traffic_light`, `traffic_sign`)

> **Lưu ý dữ liệu & quyền riêng tư (`QCD-25`, `QCD-26`):**
> Toàn bộ dữ liệu video và 200 ảnh frame (`raw/`, `clips/`, `frames/`, `keyframes/`, `contact_sheets/`, `form_evidence/`) được chặn trong `.gitignore` và chỉ lưu nội bộ trên Google Drive của nhóm/lớp, **không đẩy lên kho mã công khai**. Nguồn gốc và giấy phép của 10 clip được khai báo đầy đủ trong `sources.csv` và `CREDITS.md`.

---

## 1. Cấu trúc thư mục trên GitHub

```text
├── CREDITS.md                  # Nguồn gốc & giấy phép chi tiết của 10 video clip
├── sources.csv                 # Bảng khai báo nguồn chuẩn 12 cột (kiểm mã QCD-25)
├── dataset_manifest.csv        # Thông số kỹ thuật (độ phân giải, độ sáng, mức chuyển động)
├── cvat_labels_v0.json         # Cấu hình nhãn Raw JSON import trực tiếp vào CVAT
├── guideline_v0.pdf            # Bộ hướng dẫn gán nhãn v0 (1 trang Core Spec + Phụ lục)
├── guideline_v0.docx           # Bản Word gốc để cập nhật sang guideline_v1.pdf
├── guideline_v0.md             # Bản Markdown phục vụ so sánh diff v0 -> v1
├── changelog.md                # Nhật ký thay đổi v0 -> v1 gắn mã CR-Form đã duyệt
├── prelabel_report.md          # Báo cáo đánh giá model Pre-label (accept/edit/delete/missed)
├── edge_cases.csv              # Nhật ký >= 5 ca khó (phân loại A/B/C/D)
├── change_requests_forms.md    # Nội dung 3 đề xuất sửa Guideline gửi qua Google Form
├── iaa_report.md               # Báo cáo mức đồng thuận IAA (v0 -> v1)
├── qc2_sheet.csv               # Phiếu kiểm tra chất lượng mẫu (>= 60 nhãn + QCD-25..27)
├── decision.md                 # Memo quyết định 5 dòng (Release / Hold / Rework)
├── cvat_export/                # Nơi chứa các file XML (CVAT for video 1.1) & team-gold
├── code/                       # Bộ công cụ Python tự viết (thuần thư viện chuẩn)
│   ├── cvat_xml_utils.py       # Parser đọc XML CVAT 1.1 (box, polygon, polyline, attributes)
│   ├── iaa_video.py            # Tính F1, độ lệch polyline (px), Cohen's kappa, ID switch, Flicker
│   ├── prelabel_eval.py        # Đếm tự động accept / edit / delete / missed cho Task 2
│   ├── qc_tracks.py            # Quét lỗi QCV-22..24 & trích >= 60 mẫu kiểm cho Phiếu QC 2
│   ├── cut_and_contact_sheet.py# Đọc sources.csv cắt 20 frame (1280px, 5fps) & ghép lưới 5x4
│   ├── validate_qcd.py         # Kiểm tự động mã dữ liệu QCD-25 & QCD-27 (0 frame trùng)
│   ├── blur_privacy.py         # Làm mờ biển số xe, mặt người & GPS (tuân thủ QCD-26)
│   └── test_metrics_hand_calc.py # Unit test đối chiếu ví dụ tính tay cả 5 chỉ số
└── scripts/
    ├── process_videos.py       # Script tiền xử lý clip & trích xuất keyframe
    └── generate_guideline_v0.py# Script xuất bộ tài liệu Guideline v0
```

---

## 2. Danh mục đầy đủ 27 file XML gán nhãn (`c01` → `c10` — 10/10 Clip)

| Clip | Vai trò | Round 1 (`v0`) | Round 2 (`v1` — sau Đổi vai) | Bản chốt chuẩn (`team_gold` / bàn giao) |
| :---: | :--- | :--- | :--- | :--- |
| **`c01`** | **Overlap #1** *(Giao lộ đêm Hà Nội)* | `annotator1`, `annotator2`, `annotator3` | `r2_annotator2`, `r2_annotator3`, `r2_annotator4` (Ánh) | `teamA_c01_team_gold.xml` |
| **`c02`** | **Overlap #2** *(Phố Hà Nội ban ngày)* | `annotator1`, `annotator2`, `annotator3` | `r2_annotator2`, `r2_annotator3`, `r2_annotator4` (Ánh) | `teamA_c02_team_gold.xml` |
| `c03` | Clip riêng *(Đường nhiều làn đông xe)* | `annotator1`, `annotator2` | — | `teamA_c03_team_gold.xml` |
| `c04` | Clip riêng *(Phố nhỏ đường ướt vạch mờ)* | `annotator1` (Việt) | — | `teamA_c04_annotator1.xml` |
| `c05` | Clip riêng *(Trục đô thị bó vỉa & biển báo)* | `annotator2` (Bằng), `annotator3` (Tâm) | — | `teamA_c05_annotator2/3.xml` |
| `c06` | Clip riêng *(Ngã tư lớn nhiều cụm đèn)* | `annotator2` (Bằng), `annotator3` (Tâm) | — | `teamA_c06_annotator2/3.xml` |
| `c07` | Clip riêng *(Đường nhiều làn & biển chỉ dẫn)* | Pre-label SAM 3 → rà chỉnh | — | `teamA_c07_team_gold.xml` |
| `c08` | Clip riêng *(Ngã tư Huế 3 biển QCVN 41)* | Pre-label SAM 3 → rà chỉnh | — | `teamA_c08_team_gold.xml` |
| `c09` | Clip riêng *(Công trường & đèn tín hiệu)* | Pre-label SAM 3 → rà chỉnh | — | `teamA_c09_team_gold.xml` |
| `c10` | Clip riêng *(Hầm / cầu cạn phân cách cứng)* | `annotator4` (Ánh) | — | `teamA_c10_team_gold.xml` |

---

## 3. Hướng dẫn chạy nhanh các công cụ trong `code/`

```bash
# 1. Kiểm chứng các hàm tính chỉ số bằng ví dụ tính tay nhỏ (Mục 11)
python3 code/test_metrics_hand_calc.py

# 2. Kiểm tra quy cách dữ liệu QCD-25 & QCD-27 (khi có thư mục frames/ tại máy local)
python3 code/validate_qcd.py

# 3. Đánh giá Pre-label (Task 2)
python3 code/prelabel_eval.py cvat_export/prelabel.xml cvat_export/edited.xml

# 4. Đo đồng thuận IAA giữa các Annotator (Task 4 & Task 6)
python3 code/iaa_video.py \
  cvat_export/teamA_c01_annotator1.xml \
  cvat_export/teamA_c01_annotator2.xml \
  cvat_export/teamA_c01_annotator3.xml \
  --out iaa_v0_output.md

# 5. Quét lỗi Track (QCV-22, QCV-23, QCV-24) & trích >= 60 mẫu kiểm QC 2 (Task 6)
python3 code/qc_tracks.py cvat_export/*.xml --sample-csv qc2_sampled_65.csv

# 6. Làm mờ biển số xe & mặt người trước khi đưa ảnh vào Form / Slide (QCD-26)
python3 code/blur_privacy.py input_frame.jpg output_blurred.jpg --box 565,525,665,588
```
