# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v1.0 (SAU TRIAGE)

- **Bài thực hành:** Lab Ngày 20 · Xưởng nhãn video Road/SVM (Hệ quy chiếu Road v2.0 & QCVN 41)
- **Thay đổi so với v0:** Bổ sung 3 quy tắc đã được Coach duyệt qua Form (`CR-teamA-01`, `CR-teamA-02`, `CR-teamA-03`) và chốt 2 ca biên (`EC-05`, `EC-06`).

---

## 1. Phạm vi 5 Lớp nhãn chính & Thuộc tính chuẩn (Giữ nguyên từ v0)

| Lớp nhãn (CVAT) | Hình học | Thuộc tính bắt buộc | Ngưỡng & Quy tắc vẽ |
| :--- | :--- | :--- | :--- |
| `lane` | Polyline | `line_style` (`solid\|dashed\|double`), `color` (`white\|yellow`), `occluded` | Vẽ từ gần → xa theo tâm vạch (sai số `≤ 5 px`). **Mới (`CR-teamA-01`):** Gộp toàn bộ chuỗi vạch đứt cùng làn thành **1 track duy nhất**. |
| `road_curb` | Polyline | `curb_type` (`sidewalk\|median\|barrier`), `side` (`left\|right`), `occluded` | Vẽ sát chân bó vỉa tiếp giáp mặt nhựa; nối qua xe máy/xe đỗ che khuất và bật `occluded = true` (`CR-teamA-01`). |
| `drivable` | Polygon | `surface` (`normal\|wet_glare\|construction`) | Lách sát đáy bánh xe di chuyển; **Mới (`CR-teamA-03`):** Dừng ở rãnh bó vỉa / mép ngoài hàng xe đỗ tĩnh, tại ngã tư không vạch chỉ mở tới góc bo vỉa đầu tiên. |
| `traffic_light` | Box 2D | `color` (`red\|yellow\|green\|off_unknown`), `relevance` (`ego_relevant\|other_dir`), `occluded` | **Mới (`CR-teamA-02`):** Khoanh sát viền hộp vỏ đèn vật lý (bỏ cột đỡ, **không** ôm quầng sáng loá `bloom` ban đêm); cạnh ngắn `≥ 10 px` (lớn nhất `≥ 12 px`). |
| `traffic_sign` | Box 2D | `sign_group` (`prohibitory\|warning\|mandatory\|guide_info\|unknown`), `occluded` | Cạnh ngắn `≥ 12 px`, bỏ cột đỡ, loại trừ biển quảng cáo cửa hàng (`c04`, `c05`). |

---

## 2. Các Quy tắc Cập nhật Chính thức ở v1.0 (Trỏ theo CR-Form)

1. **`CR-teamA-01` — Nối Track & Vạch đứt khi bị che khuất (`lane`, `road_curb`):**
   - Toàn bộ các nét vạch đứt cùng một làn gộp thành **1 track `lane` duy nhất**.
   - Khi bị xe máy/ô tô che một phần nhưng còn thấy `≥ 20%` chiều dài hoặc thấy rõ hai đầu trước–sau vật che, hoặc bị che kín `≤ 5 frame` rồi xuất hiện lại đúng quỹ đạo: **giữ nguyên Track ID cũ**, nối mượt qua vật che và bật `occluded = true`. Chỉ đóng track (`outside = 1`) khi mất dấu `> 5 frame`.
2. **`CR-teamA-02` — Biên Box `traffic_light` ban đêm & Ngưỡng kích thước:**
   - Chỉ khoanh vừa khít **hộp vỏ đèn vật lý**; cấm khoanh rộng ra quầng sáng loá `bloom/glare` ban đêm (`c01`).
   - Đóng track (`outside = 1`) ngay tại frame đầu tiên hộp đèn xuống dưới ngưỡng (`cạnh ngắn < 10 px` trên ảnh gốc `1280×720`), không tự ý gán màu cho đèn quá nhỏ.
3. **`CR-teamA-03` — Biên Polygon `drivable` & Vùng không gán:**
   - Tại phố nhỏ không vạch có xe máy dựng sát vỉa hè (`c04`, `c08`), biên `drivable` dừng tại **mép ngoài hàng xe đỗ tĩnh**, không luồn vào kẽ xe đỗ.
   - Tại ngã tư không vạch (`c08`), chỉ mở ngang tới **mép góc bo vỉa hè đầu tiên** của nhánh rẽ.
   - Tuyệt đối không kéo polygon đè lên dải chữ GPS/timestamp (`c07`, `c08`) và bóng phản chiếu kính (`c03 f04` đánh dấu `occluded = true`, `c10`).
4. **Chốt ca khó từ Pilot/Round 1 (`EC-05`, `EC-06`):**
   - Vạch quá mờ dưới bóng cây/mặt đường ướt không phân biệt được qua `≥ 3 frame` liên tiếp → **không vẽ `lane`**, chỉ gán `drivable` và `road_curb` (`EC-05`).
   - Đèn LED đếm giây tách rời hộp đèn chính: giữ quy ước không gán riêng nếu nằm ngoài hộp vỏ đèn.
