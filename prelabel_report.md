# Báo Cáo Đánh Giá Pre-label Trên Cảnh Giao Thông Việt Nam (Task 2)

- **Người thực hiện**: Ánh (Reviewer / QA Round 1)
- **Clip chạy thử**: `c06` / `c03` (20 frame liên tiếp, `1280x720`)
- **Công cụ đếm tự động**: `python3 code/prelabel_eval.py prelabel.xml edited.xml`

---

## 1. Model lựa chọn theo từng nhóm lớp

| Nhóm phần tử đường | Model sử dụng | Lý do chọn & Khả năng chạy thực tế |
| :--- | :--- | :--- |
| `traffic_light`, `traffic_sign` | `YOLOv8n / YOLO11n (COCO)` *(hoặc model nhóm chọn)* | Chạy nhẹ trên CPU; phát hiện sẵn khung `traffic light`, nhưng chưa phân loại nhóm biển báo QCVN 41 Việt Nam |
| `drivable`, `lane`, `road_curb` | `SegFormer / YOLOP` *(hoặc gán bán tự động Keyframe + Interpolation CVAT)* | Gợi ý biên vùng mặt đường cơ bản trên đoạn vạch rõ; yếu trên phố xe máy che vạch hoặc vạch mờ |

---

## 2. Thống kê 10 Track đầu tiên trên Clip thử nghiệm

| Phân loại xử lý | Số lượng Track | Tỉ lệ (%) | Ghi chú cụ thể |
| :--- | :---: | :---: | :--- |
| **Giữ nguyên (`accept`)** | `... / 10` | `...%` | Khung đúng vị trí và giữ ổn định suốt clip |
| **Phải sửa (`edit`)** | `... / 10` | `...%` | Phải co chỉnh biên hoặc bổ sung thuộc tính màu đèn / nhóm biển QCVN 41 |
| **Phải xoá (`delete`)** | `... / 10` | `...%` | Bắt nhầm biển quảng cáo cửa hàng / đèn hậu xe máy thành đèn giao thông |
| **Bỏ sót (`missed` — vẽ mới)** | `+... track` | — | Người gán phải tự tạo track mới bằng Keyframe + Interpolation |
| **Số ID switch trước khi sửa** | `... lần` | — | Do model gán từng ảnh rời hoặc đứt track khi xe máy chạy cắt mặt |

---

## 3. Ba hạn chế / chỗ Model bỏ sót điển hình trên cảnh Việt Nam (đã đưa vào `edge_cases.csv`)
1. **Bỏ sót biển báo QCVN 41 Việt Nam (`traffic_sign`)**: Model học trên COCO chỉ biết `stop sign` bát giác của Mỹ/Âu, bỏ sót hoàn toàn **biển cấm tròn viền đỏ** (cấm đỗ, cấm rẽ trái trên cột sơn đỏ-trắng ở `c01`, `c08`) và **biển chỉ dẫn hình chữ nhật nền xanh**.
2. **Đứt hoặc mất vạch làn (`lane`, `road_curb`) khi xe máy che khuất**: Dòng xe máy dày đặc chạy đè lên bó vỉa và vạch đứt (`c01`, `c03`, `c04`) làm model ngắt vụn vạch hoặc khoanh lẹm vùng `drivable`.
3. **Không gán được thuộc tính màu đèn & nhầm đèn đếm ngược / quầng loá đêm**: Model không xuất thuộc tính `color` (`red`/`yellow`/`green`) và dễ bắt lố cả quầng sáng `bloom` ban đêm (`c01`).

## 4. Quyết định dùng Pre-label cho Round 1 (2 dòng lý do)
- Chỉ giữ pre-label cho các khung `traffic_light` rõ nét để tiết kiệm thao tác tìm vị trí ban đầu, nhưng bắt buộc kiểm lại thuộc tính `color` theo cấp **Track**.
- Với `lane`, `road_curb`, `drivable` và `traffic_sign` QCVN 41: vẽ trực tiếp trên CVAT bằng **Keyframe cách quãng (4–5 frame/lần) + nội suy (Interpolation)** nhanh và chính xác hơn sửa nhãn rác của model.
