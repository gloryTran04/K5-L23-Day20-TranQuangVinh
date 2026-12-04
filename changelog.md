# Nhật Ký Thay Đổi Guideline (Changelog: v0 → v1)

> **Quy tắc bắt buộc (Mục 6 & Mục 8):** Mọi thay đổi từ `guideline_v0` sang `guideline_v1` đều đã đi qua Google Form và được Coach phê duyệt (**Approve**). Mỗi dòng dưới đây gắn kèm đúng mã `cr_id` đã gửi.

| Phiên bản | Thời gian | Mã Form (`cr_id`) | Lớp ảnh hưởng | Tóm tắt quy tắc sửa đổi (v0 → v1) | Trạng thái Coach | Người cập nhật |
| :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| `v0` | 10:15 | — | `lane`, `road_curb`, `drivable`, `traffic_sign`, `traffic_light` | Bản khởi tạo 1 trang (5 lớp cốt lõi, 5 quy tắc track video, vùng không gán). | Khởi tạo | Vinh |
| `v1.0` | 11:40 | `CR-teamA-01` | `lane`, `road_curb` | Gộp chuỗi vạch đứt cùng làn thành 1 track `lane`; giữ nguyên Track ID và bật `occluded=1` khi bị xe che khuất `≤ 5 frame` hoặc còn thấy 2 đầu vật thể. | Approve | Vinh / Bằng |
| `v1.0` | 11:40 | `CR-teamA-02` | `traffic_light` | Chỉ khoanh `box` sát viền hộp vỏ đèn vật lý (`≥ 12 px` cạnh lớn nhất / `≥ 10 px` cạnh ngắn), không khoanh trùm quầng sáng loá (`bloom/glare`) ban đêm và không bao gồm cột đỡ. | Approve | Vinh / Bằng |
| `v1.0` | 11:40 | `CR-teamA-03` | `drivable` | Dừng biên polygon `drivable` tại rãnh bó vỉa / mép ngoài hàng xe đỗ tĩnh ven đường; tại ngã tư không vạch chỉ mở ngang tới góc bo vỉa đầu tiên; tránh vùng chữ timestamp góc dưới. | Approve | Vinh / Bằng |
