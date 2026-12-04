# Bao cao danh gia Pre-label (Task 2)

- Nguoi thuc hien: Anh (Reviewer / QA Round 1)
- Clip thu nghiem: `c06` (20 frame, `1280x720`) va pre-label toan bo 8 clip rieng `c03-c10`
- Cong cu doi chieu: `python3 code/prelabel_eval.py`

## 1. Model lua chon

| Lop nhan | Model / Prompt | Hinh trong CVAT | Han che ghi nhan |
| :--- | :--- | :--- | :--- |
| `traffic_light` | `facebook/sam3` (SAM 3 Video, T4 GPU) | Box | Thieu thuoc tinh `color`/`relevance`; con box nho < 10 px |
| `traffic_sign` | `facebook/sam3` (prompt `traffic sign`) | Box | Bat nham bien quang cao cua hang o `c05` |
| `drivable` | `facebook/sam3` (prompt `road surface`) | Polygon | On dinh tren cao toc/nga tu, can sua bien xe do |
| `lane` | `facebook/sam3` (prompt `lane marking`) | Polyline | Bi ngat thanh nhieu track ngan khi xe may che |
| `road_curb` | `facebook/sam3` (prompt `road curb`) | Polyline | Thieu thuoc tinh `curb_type`/`side` |

## 2. Thong ke 10 Track dau tien tren clip `c06` (ID 0–9, lop `traffic_light`)

*(Theo bao cao pre-label SAM 3 cua Anh trong `Day20_Prelabel_Report.md`)*

| Chi so | So luong | Ti le (%) | Ghi chu |
| :--- | :---: | :---: | :--- |
| Giu nguyen (`accept`) | 0 / 10 | 0% | Toa do box dung o f00-f11 nhung thieu thuoc tinh |
| Phai sua (`edit`) | 10 / 10 | 100% | Phai dien `color`, `relevance`, `occluded` va bat `outside` cho 2 box < 10 px |
| Phai xoa (`delete`) | 0 / 10 | 0% | Khong xoa track nao trong 10 track dau |
| Bo sot (`missed`) | Can ra them | — | Chua do het toan bo clip rieng |
| ID switch truoc khi sua | 0 | — | SAM 3 Video giu ID theo doi tuong trong tung clip |

## 3. Ba cho model yeu / bo sot tren canh Viet Nam

1. **Khong gan duoc thuoc tinh:** SAM 3 chi xuat hinh hoc, toan bo thuoc tinh (`color`, `relevance`, `sign_group`, `line_style`, `curb_type`, `side`) phai dien tay va kiem tra chong flicker.
2. **Bat nham bien quang cao & box duoi nguong:** Tai `c05`, SAM 3 xuat 13 track `traffic_sign` bao gom bien cua hang (`Agribank 50m`, `Klever Fruit`); tai `c06`, 2 box den o f05 va f11 chi dat 4 px va 3 px (< nguong 10 px).
3. **Thieu nhan o clip dong xe / duong hep VN:** `c04` khong bat duoc `traffic_sign`, `c08` va `c10` khong bat duoc `traffic_light`, `lane` bi dut doan nhieu o `c03` (18 track) va `c06` (35 track).

## 4. Quyet dinh cho Round 1

- Dung file SAM 3 cua Anh lam ban khoi tao cho 8 clip rieng (`c03-c10`) de tiet kiem thoi gian khoanh vung `drivable` va vi tri den/bien.
- Bat buoc loc bo track duoi nguong (< 10 px den, < 12 px bien), xoa bien quang cao, gop vach dut thanh 1 track va dien thuoc tinh o cap Track truoc khi ban giao.
