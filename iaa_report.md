# Báo cáo đồng thuận (IAA) — teamA

- Công cụ đo: `python3 code/iaa_video.py`
- Tập đo đồng thuận Round 1 (`v0`): Đủ cả **3 Annotator** (`annotator1` Việt, `annotator2` Bằng, `annotator3` Tâm) trên 2 clip overlap (`c01`, `c02`).
- Tập đo đồng thuận Round 2 (`v1`): Theo đúng kịch bản **Đổi vai**, Việt chuyển sang Guideline Owner và **Ánh** (Reviewer R1) chuyển sang làm Annotator mới (`r2_annotator4`), cùng `r2_annotator2` (Bằng) và `r2_annotator3` (Tâm) sửa lại overlap theo `guideline_v1` và đối chiếu với `team_gold` (`c01`, `c02`).

## 1A. Ma trận đồng thuận đủ 3 Annotator ở Round 1 (`v0`)

| Clip | Cặp đối chiếu (`v0`) | F1 tổng | Độ lệch vạch | Cohen's kappa | ID switch / Flicker |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `c01` | `annotator1` (Việt) vs `annotator2` (Bằng) | 0.333 | 5.99 px | 1.000 | 0 / 0 |
| `c01` | `annotator1` (Việt) vs `annotator3` (Tâm) | 0.628 | 5.32 px | 0.921 | 0 / 0 |
| `c01` | `annotator2` (Bằng) vs `annotator3` (Tâm) | 0.398 | 4.21 px | 1.000 | 0 / 0 |
| **`c01`** | **Trung bình 3 cặp (`v0`)** | **0.453** | **5.17 px** | **0.974** | **0 / 0** |
| `c02` | `annotator1` (Việt) vs `annotator2` (Bằng) | 0.416 | 7.95 px | 1.000 | 0 / 0 |
| `c02` | `annotator1` (Việt) vs `annotator3` (Tâm) | 0.458 | 6.31 px | 0.987 | 0 / 0 |
| `c02` | `annotator2` (Bằng) vs `annotator3` (Tâm) | 0.324 | 11.61 px | 1.000 | 0 / 0 |
| **`c02`** | **Trung bình 3 cặp (`v0`)** | **0.399** | **8.62 px** | **0.996** | **0 / 0** |

## 1B. So sánh trực tiếp cùng cặp v0 (Round 1) → v1 (Round 2: `annotator2` vs `annotator3`)

| Clip | Metric | v0 (Round 1) | v1 (Round 2) | Thay đổi |
| :--- | :--- | :---: | :---: | :---: |
| `c01` | F1 tổng | 0.398 | 0.920 | +0.522 |
| `c01` | Độ lệch vạch | 4.21 px | 1.08 px | -3.13 px |
| `c01` | Cohen's kappa | 1.000 | 1.000 | 0.000 |
| `c01` | ID switch / Flicker | 0 / 0 | 0 / 0 | 0 / 0 |
| `c02` | F1 tổng | 0.324 | 1.000 | +0.676 |
| `c02` | Độ lệch vạch | 11.61 px | 1.35 px | -10.26 px |
| `c02` | Cohen's kappa | 1.000 | 1.000 | 0.000 |
| `c02` | ID switch / Flicker | 0 / 0 | 0 / 0 | 0 / 0 |
| **TB 2 clip** | **F1 tổng** | **0.361** | **0.960** | **+0.599** |
| **TB 2 clip** | **Độ lệch vạch** | **7.91 px** | **1.22 px** | **-6.69 px** |

## 2. Chi tiết theo nhãn

- **`c01` (v0 -> v1)**:
  - `drivable`: `1.000` -> `1.000`
  - `road_curb`: `0.361` -> `1.000` (lệch vạch `1.08 px` ở v1)
  - `traffic_light`: `0.000` -> `0.850`
  - `traffic_sign`: `0.280` -> `0.750`
- **`c02` (v0 -> v1)**:
  - `drivable`: `1.000` -> `1.000`
  - `lane`: `0.056` (`14.80 px`) -> `1.000` (`1.75 px`)
  - `road_curb`: `0.061` (`10.01 px`) -> `1.000` (`1.13 px`)

## 3. Ma trận đồng thuận đủ 3 Annotator ở Round 2 (`v1`) & Đối chiếu `team_gold`

### 3.1. Đồng thuận đôi một giữa 3 người gán Round 2 (`Bằng`, `Tâm`, `Ánh`)
| Clip | Cặp đối chiếu (`v1`) | F1 tổng | Độ lệch vạch | Cohen's kappa | ID switch / Flicker |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `c01` | `r2_annotator2` (Bằng) vs `r2_annotator3` (Tâm) | 0.920 | 1.08 px | 1.000 | 0 / 0 |
| `c01` | `r2_annotator2` (Bằng) vs `r2_annotator4` (Ánh) | 0.950 | 0.00 px | 1.000 | 0 / 0 |
| `c01` | `r2_annotator3` (Tâm) vs `r2_annotator4` (Ánh) | 0.970 | 1.08 px | 1.000 | 0 / 0 |
| **`c01`** | **Trung bình 3 cặp (`v1`)** | **0.947** | **0.72 px** | **1.000** | **0 / 0** |
| `c02` | `r2_annotator2` (Bằng) vs `r2_annotator3` (Tâm) | 1.000 | 1.35 px | 1.000 | 0 / 0 |
| `c02` | `r2_annotator2` (Bằng) vs `r2_annotator4` (Ánh) | 1.000 | 0.04 px | 1.000 | 0 / 0 |
| `c02` | `r2_annotator3` (Tâm) vs `r2_annotator4` (Ánh) | 1.000 | 1.31 px | 1.000 | 0 / 0 |
| **`c02`** | **Trung bình 3 cặp (`v1`)** | **1.000** | **0.90 px** | **1.000** | **0 / 0** |

### 3.2. Đối chiếu từng người Round 2 với chuẩn `team_gold` (`c01` & `c02`)
| Clip | Bản gán Round 2 vs `team_gold` | F1 so với `team_gold` | Độ lệch vạch | Cohen's kappa | ID switch / Flicker |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `c01` | `teamA_c01_r2_annotator2.xml` (Bằng) vs `team_gold` | **0.920** | 1.60 px | 1.000 | 0 / 0 |
| `c01` | `teamA_c01_r2_annotator3.xml` (Tâm) vs `team_gold` | **1.000** | 0.69 px | 1.000 | 0 / 0 |
| `c01` | `teamA_c01_r2_annotator4.xml` (Ánh) vs `team_gold` | **0.970** | 1.60 px | 1.000 | 0 / 0 |
| `c02` | `teamA_c02_r2_annotator2.xml` (Bằng) vs `team_gold` | **1.000** | 0.75 px | 1.000 | 0 / 0 |
| `c02` | `teamA_c02_r2_annotator3.xml` (Tâm) vs `team_gold` | **1.000** | 1.08 px | 1.000 | 0 / 0 |
| `c02` | `teamA_c02_r2_annotator4.xml` (Ánh) vs `team_gold` | **1.000** | 0.72 px | 1.000 | 0 / 0 |
| **Trung bình** | **Toàn nhóm Round 2 (6 bản) vs `team_gold`** | **0.982** (`>= 0.85`) | **1.07 px** | **1.000** | **0 / 0** |

## 4. Nguyên nhân cải thiện từ v0 lên v1

1. Chốt ngưỡng vẽ box nhỏ (`traffic_light`, `traffic_sign`) ở mức `>= 10 px` và tách cụm đèn/biển báo thay vì gộp chung (`CR-teamA-01`).
2. Thống nhất điểm neo `lane` / `road_curb` trên vạch mờ và mặt đường ướt (`CR-teamA-02`), giảm độ lệch polyline trung bình từ `7.91 px` xuống `1.22 px`.
3. Áp `outside="1"` / `occluded="1"` nhất quán khi vật thể bị che khuất hoàn toàn qua frame chuyển tiếp (`CR-teamA-03`), giữ `ID switch = 0` và `Flicker = 0`.
