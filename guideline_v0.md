# GUIDELINE GÁN NHÃN VIDEO ROAD/SVM — PHIÊN BẢN v0 (BASELINE)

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
