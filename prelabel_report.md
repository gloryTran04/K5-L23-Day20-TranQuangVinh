# Báo cáo đánh giá Pre-label (Task 2)

- **Người thực hiện:** Trần Thị Ngọc Ánh (Reviewer / QA Round 1)
- **Clip thử nghiệm:** `c06` (20 frame, 1280 × 720)
- **Phạm vi pre-label:** 8 clip `c03–c10`
- **Công cụ đối chiếu:** `python3 code/prelabel_eval.py`, kết hợp đọc XML và kiểm box trên ảnh gốc

## 1. Model lựa chọn

| Lớp nhãn | Model / Prompt | Hình trong CVAT | Hạn chế ghi nhận |
| :--- | :--- | :--- | :--- |
| `traffic_light` | SAM 3 Video (`traffic light`) | Box | Cần điền `color`, `relevance`, `occluded` và loại box dưới ngưỡng kích thước. |
| `traffic_sign` | SAM 3 Video (`traffic sign`) | Box | Cần rà biển hiệu thương mại dễ bị nhận nhầm và bổ sung `sign_group`. |
| `drivable` | SAM 3 Video (`road surface`) | Polygon | Cần chỉnh biên quanh xe, bó vỉa và đảo cứng. Trên `c06`, dùng polygon mẫu ở frame 0 để SAM 3 Tracker tạo vùng cho các frame tiếp theo. |
| `lane` | SAM 3 Video (`lane marking`) | Polyline | Dự đoán có thể tách vạch thành nhiều track ngắn hoặc lệch tâm vạch. |
| `road_curb` | SAM 3 Video (`road curb`) | Polyline | Cần rà đường bám chân bó vỉa và điền `curb_type`, `side`. |

## 2. Thống kê 10 track đầu tiên trên clip `c06`

Mẫu kiểm gồm track ID 0–9, đều thuộc lớp `traffic_light`. Khi đối chiếu bản gốc và bản bàn giao, 10 track giữ nguyên tọa độ box và phạm vi frame hiển thị. Bảng dưới đây ghi **mức xử lý cần thiết để đáp ứng guideline**.

| Chỉ số | Số lượng | Tỉ lệ | Ghi chú |
| :--- | :---: | :---: | :--- |
| Giữ nguyên (`accept`) | 0 / 10 | 0% | Các track trong mẫu vẫn cần bổ sung thuộc tính. |
| Phải sửa (`edit`) | 10 / 10 | 100% | Bổ sung `color`, `relevance`, `occluded`. Rà `outside` cho track 0 tại f05 và track 5 tại f11. |
| Phải xóa (`delete`) | 0 / 10 | 0% | Chưa có track nào trong mẫu cần xóa toàn bộ. |
| Bỏ sót (`missed`) | +2 track | — | Đối chiếu bản hoàn thiện `teamA_c06_annotator2.xml` (20 track chuẩn): người gán phải bổ sung mới 1 biển báo phụ ở xa và vẽ lại 1 đoạn `road_curb` đảo dẫn hướng sau giao lộ. |
| ID switch trước khi sửa | 0 | — | SAM 3 Video giữ ID theo đối tượng trong từng clip. |

## 3. Các điểm cần rà từ kết quả pre-label

1. **Thiếu thuộc tính.** Cả 10 track đèn đã kiểm đều cần bổ sung thuộc tính theo guideline.
2. **Box dưới ngưỡng.** Tại `c06`, track 0 ở f05 có cạnh ngắn 4 px và track 5 ở f11 có cạnh ngắn 3 px. Cả hai đều dưới ngưỡng 10 px cho đèn.
3. **Nguy cơ bỏ sót hoặc tách track.** XML `c04` có 0 track `traffic_sign`, XML `c08` có 0 track `traffic_light` và `lane`, XML `c10` có 0 track `traffic_light`. Cần đối chiếu ảnh trước khi xác nhận các ca `missed`. Ở `c06`, bản SAM 3 gốc có 66 track `lane`, trong đó 48 track chỉ hiển thị 1–3 frame.

## 4. Quyết định cho Round 1

Dùng bản SAM 3 làm nhãn khởi tạo cho `c03–c10` để tiết kiệm thời gian xác định vị trí đèn, biển và vùng xe chạy. Trước khi bàn giao, rà các box dưới ngưỡng, loại nhãn nhận nhầm, kiểm tim vạch và chân bó vỉa, giữ ID nhất quán và điền thuộc tính theo guideline.

Gói bàn giao gồm **8 XML dạng Track (`submissions/reviewer/day20_c03_c10_sam3_tracks.zip`), tổng 204 track**. Riêng `c06` có **61 track thuộc đủ 5 lớp**, gồm **3 track bó vỉa** và **1 track vùng xe chạy**. Khi chạy tự động `python3 code/prelabel_eval.py c06_sam3_5labels_raw.xml cvat_export/teamA_c06_annotator2.xml` trên toàn bộ 61 track của `c06`, kết quả đối chiếu tổng thể đạt: **Giữ (`accept`) = `0 / 61 (0.0%)`**, **Sửa (`edit`) = `20 / 61 (32.8%)`**, **Xoá (`delete`) = `41 / 61 (67.2%` — chủ yếu là các đoạn `lane` đứt vụn 1–3 frame và box đèn ở xa `< 10 px`)**.
