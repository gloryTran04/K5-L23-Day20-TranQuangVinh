# 3 Mẫu Đề Xuất Sửa Guideline (Google Form Của Lớp — Task 5)

> **Hướng dẫn cho Vinh (Bước 5):** Copy trực tiếp từng trường dưới đây dán vào Google Form của lớp. Ảnh bằng chứng đính kèm lấy trong thư mục `form_evidence/` (đã chạy `code/blur_privacy.py` làm mờ biển số xe, mặt người và góc timestamp đúng chuẩn mã **`QCD-26`**).

---

## Form 1 — Quy tắc nối Track & vẽ Polyline khi vạch/bó vỉa bị xe che khuất (`CR-teamA-01`)
- **`cr_id`**: `CR-teamA-01`
- **`team`**: `teamA`
- **`proposer`**: `Vinh`
- **`evidence`**: `c01 f10–f20` và `c03 f08–f18` (ảnh đính kèm: `form_evidence/c01_f15_blurred.jpg`, `form_evidence/c03_f12_blurred.jpg`)
- **`current_rule`**: Guideline v0 quy định: *"Mỗi vạch làn (`lane`) hoặc mép đường (`road_curb`) giữ nguyên một ID suốt clip; khi bị xe che thì đánh dấu `occluded`."*
- **`problem`**: Quy tắc hiện tại chưa nói rõ 2 điểm khiến người gán hiểu theo hai cách: (1) Với vạch đứt phân làn (`c03`), vẽ 1 polyline chung dọc suốt chuỗi vạch đứt của làn đó hay tách mỗi nét sơn đứt thành 1 track riêng? (2) Khi xe máy/ô tô che khuất một đoạn giữa của `lane`/`road_curb` (`c01`), vẽ nối thẳng qua thân xe kèm `occluded=1` hay ngắt thành 2 track rời (gây nhảy ID switch cao)?
- **`proposed_rule`**:
  1. Cả một chuỗi vạch đứt phân chia cùng hai làn xe được gán là **1 track `lane` duy nhất** (polyline đi qua tâm các nét vạch theo hướng xe chạy).
  2. Nếu phần tử đường (`lane`, `road_curb`) bị xe/người che khuất một phần nhưng vẫn nhìn thấy tối thiểu **20% chiều dài** hoặc thấy rõ **hai đầu trước–sau** vật che (hoặc bị che khuất hoàn toàn tối đa **≤ 5 frame liên tiếp** rồi xuất hiện lại đúng quỹ đạo), bắt buộc **giữ nguyên Track ID cũ**, nội suy đường nối mượt qua vùng che và bật `occluded=1`. Chỉ đóng track (`outside=1`) khi bị che hoàn toàn **> 5 frame** mà không xác định chắc chắn được điểm nối.
- **`impact`**: Ảnh hưởng trực tiếp lớp `lane` và `road_curb` — ước lượng phải gộp/sửa lại **6–8 track** trên 2 overlap clip (`c01`, `c03`) và khoảng **12 track** trên các clip riêng đông xe (`c04`, `c05`), giúp triệt tiêu lỗi ID switch.
- **`status` / `coach_note`**: Approve — đã chốt vào `guideline_v1.md` và áp dụng ở Round 2.

---

## Form 2 — Quy tắc khoanh Box `traffic_light` ban đêm khi bị loá sáng (`CR-teamA-02`)
- **`cr_id`**: `CR-teamA-02`
- **`team`**: `teamA`
- **`proposer`**: `Vinh`
- **`evidence`**: `c01 f01–f20` (ảnh đính kèm: `form_evidence/c01_f15_blurred.jpg`)
- **`current_rule`**: Guideline v0 quy định: *"Gán khung chữ nhật (`box`) ôm sát đèn tín hiệu giao thông (`traffic_light`) kèm thuộc tính màu đèn hiện tại (`color`)."*
- **`problem`**: Trong cảnh ban đêm (`c01`), bóng đèn xanh phát quầng sáng loá (`bloom/halo`) tràn ra ngoài vỏ hộp đèn và lấn sát vào biển cấm tròn bên cạnh. Một người khoanh ôm cả quầng loá sáng lớn (làm diện tích box phình gấp 2.2 lần, khiến IoU giữa hai người tụt xuống `< 0.45`), trong khi người kia chỉ khoanh phần hộp vỏ đèn vật lý.
- **`proposed_rule`**: Khung `box` của `traffic_light` chỉ khoanh sát **viền hộp vỏ đèn vật lý** (bao gồm các bóng đèn thuộc cùng một cụm hộp đèn, **không** bao gồm trụ cột đỡ và **không** mở rộng theo quầng tia sáng loá `bloom/glare` ban đêm). Chỉ bắt đầu mở track khi kích thước cạnh lớn nhất của hộp đèn đạt **≥ 12 px** và phân biệt được trạng thái màu (`red` / `yellow` / `green` / `unknown`).
- **`impact`**: Ảnh hưởng lớp `traffic_light` — cần co gọn lại khung `box` ở **2 track** trên `c01` (20 frame) và rà lại **3 track** đèn ở xa trên `c03, c06`, giúp tăng IoU khớp khung từ `< 0.50` lên `> 0.80`.
- **`status` / `coach_note`**: Approve — đã chốt vào `guideline_v1.md` và áp dụng ở Round 2.

---

## Form 3 — Quy tắc biên Polygon `drivable` tại ngã tư & đường không vạch có xe đỗ ven đường (`CR-teamA-03`)
- **`cr_id`**: `CR-teamA-03`
- **`team`**: `teamA`
- **`proposer`**: `Vinh`
- **`evidence`**: `c08 f10–f20` và `c04 f01–f20` (ảnh đính kèm: `form_evidence/c08_f16_blurred.jpg`)
- **`current_rule`**: Guideline v0 quy định: *"Vẽ polygon `drivable` bao phủ toàn bộ phần mặt đường mà xe đang đi có thể di chuyển hợp lệ."*
- **`problem`**: Ở phố nhỏ và ngã tư Việt Nam không có vạch kẻ làn (`c04`, `c08`), hai bên đường có hàng xe máy dựng sát vỉa hè/hiên nhà và tại ngã tư có các nhánh rẽ ngang. Có hai cách hiểu khác nhau: (1) kéo `drivable` xuyên qua hàng xe máy đỗ tới sát tường nhà hay dừng ở mép ngoài hàng xe đỗ? (2) tại ngã tư 4 hướng, có khoanh sâu vào hai nhánh đường cắt ngang không?
- **`proposed_rule`**:
  1. Biên hai bên của `drivable` dừng tại **bó vỉa/rãnh thoát nước (`road_curb`)** hoặc **đường bao mép ngoài của dãy xe/vật cản đỗ cố định ven đường** (không khoanh trùm lên vỉa hè và không luồn vào khoảng hẹp giữa các xe đang đỗ tĩnh). Với xe đang di chuyển trên lòng đường, vẫn khoanh vùng mặt đường liền mạch phía dưới/quanh xe hoặc cắt sát chân bánh xe theo quy ước thống nhất của nhóm.
  2. Tại giao lộ không vạch (`c08`), `drivable` bao phủ mặt đường trục đi thẳng phía trước tới chân trời khả kiến và mở sang miệng nhánh rẽ ngang tối đa đến **mép góc bo vỉa hè đầu tiên** (không kéo sâu vào lòng phố ngang khuất tầm nhìn).
  3. Không kéo polygon đè lên vùng chữ timestamp/GPS đã khai báo trong **Vùng không gán**.
- **`impact`**: Ảnh hưởng lớp `drivable` — chỉnh lại biên polygon trên **1 track × 20 frame** của `c03`, `c04`, `c08` (tổng cộng khoảng **3–4 track**), nâng Polygon IoU đồng thuận lên `> 0.85`.
- **`status` / `coach_note`**: Approve — đã chốt vào `guideline_v1.md` và áp dụng ở Round 2.
