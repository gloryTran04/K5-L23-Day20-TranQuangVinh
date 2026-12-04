# Báo Cáo Mức Đồng Thuận Giữa Người Gán Nhãn (IAA Report: v0 → v1)

- **Nhóm**: `teamA` (Vinh, Ánh, Việt, Bằng, Tâm)
- **Overlap clips sử dụng**:
  - `c01` (`clip_01`): Giao lộ đô thị Hà Nội ban đêm (đèn xanh, 2 biển báo QCVN 41, xe máy che khuất bó vỉa) — 20 frame.
  - `c03` (`clip_03`): Giao lộ & trục nhiều làn Hà Nội ban ngày (đông ô tô/xe máy che vạch đứt) — 20 frame.
- **Công cụ tính toán**: Chạy tự động bằng `python3 code/iaa_video.py cvat_export/teamA_c01_annotator1.xml cvat_export/teamA_c01_annotator2.xml cvat_export/teamA_c01_annotator3.xml`

---

## 1. Bảng so sánh 5 chỉ số bắt buộc (Round 1 `v0` → Round 2 `v1`)

| Chỉ số đo đồng thuận | Kết quả `v0` (Round 1) | Kết quả `v1` (Round 2) | Chênh lệch (`v0 → v1`) | Ngưỡng đạt / Đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **1. F1 trung bình các lớp** (`IoU ≥ 0.5`) | `...` | `...` | `+...` | Tốt khi tiến gần `≥ 0.85` |
| **2. Độ lệch đường vạch `lane` / `road_curb` (px)** | `... px` | `... px` | `-... px` | Đạt khi `≤ 5.0 px` |
| **3. Cohen's kappa (thuộc tính màu đèn, nhóm biển)** | `...` | `...` | `+...` | Tốt khi `≥ 0.80` (`< 0.60` cần sửa luật) |
| **4. Số lần ID switch (đổi ID giữa chừng)** | `...` | `...` | `-...` | Giảm mạnh nhờ `CR-teamA-01` |
| **5. Số lần Flicker (nhảy thuộc tính qua lại)** | `...` | `...` | `-...` | Đạt chuẩn ổn định theo track |

---

## 2. Chi tiết F1 theo từng lớp nhãn

| Lớp nhãn | F1 ở `v0` | F1 ở `v1` | Nguyên nhân cải thiện / Nhận xét |
| :--- | :---: | :---: | :--- |
| `lane` (polyline) | `...` | `...` | Thống nhất vẽ 1 track suốt chuỗi vạch đứt & nối qua xe che (`CR-teamA-01`) |
| `road_curb` (polyline) | `...` | `...` | Không tách lẻ track khi xe máy che khuất ở `c01` (`CR-teamA-01`) |
| `drivable` (polygon) | `...` | `...` | Chuẩn hoá biên dừng trước dãy xe đỗ tĩnh & góc ngã tư (`CR-teamA-03`) |
| `traffic_light` (box + `color`) | `...` | `...` | Bỏ quầng loá sáng `bloom` khỏi khung box ban đêm (`CR-teamA-02`) |
| `traffic_sign` (box + `group`) | `...` | `...` | Đồng nhất phân nhóm biển cấm tròn viền đỏ vs biển chỉ dẫn xanh QCVN 41 |

---

## 3. Ba chỗ đồng thuận thấp nhất ở `v0` đã đưa sang Task 5 (Triage)
1. **Lớp `traffic_light` tại `c01` (`f01–f20`)**: Lệch kích thước box do quầng loá sáng ban đêm → xử lý bằng `CR-teamA-02`.
2. **Lớp `lane` & `road_curb` tại `c01` (`f10–f20`) và `c03` (`f08–f18`)**: Tách/ngắt track khác nhau khi bị xe máy/ô tô che khuất → xử lý bằng `CR-teamA-01`.
3. **Lớp `drivable` tại đường đông xe / ngã tư không vạch**: Khác nhau ở ranh giới dãy xe đỗ ven đường → xử lý bằng `CR-teamA-03`.
