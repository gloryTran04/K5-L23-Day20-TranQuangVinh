# Báo cáo đồng thuận (IAA) — teamA

- Công cụ đo: `python code/iaa_video.py`
- Cặp annotator đo đồng thuận: `annotator2` (Bằng) vs `annotator3` (Tâm) trên 2 clip overlap (`c01`, `c02`), kèm đối chiếu `team_gold` trên `c01`.

## 1. So sánh v0 (Round 1) vs v1 (Round 2)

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

## 3. Đối chiếu `team_gold` (c01)

- So sánh `teamA_c01_r2_annotator2.xml` vs `teamA_c01_team_gold.xml`:
  - F1 tổng: **0.920**
  - Độ lệch vạch: **1.6 px**
  - Cohen's kappa: **1.000**
  - ID switch: **0**, Flicker: **0**

## 4. Nguyên nhân cải thiện từ v0 lên v1

1. Chốt ngưỡng vẽ box nhỏ (`traffic_light`, `traffic_sign`) ở mức `>= 10 px` và tách cụm đèn/biển báo thay vì gộp chung (`CR-teamA-01`).
2. Thống nhất điểm neo `lane` / `road_curb` trên vạch mờ và mặt đường ướt (`CR-teamA-02`), giảm độ lệch polyline trung bình từ `7.91 px` xuống `1.22 px`.
3. Áp `outside="1"` / `occluded="1"` nhất quán khi vật thể bị che khuất hoàn toàn qua frame chuyển tiếp (`CR-teamA-03`), giữ `ID switch = 0` và `Flicker = 0`.
