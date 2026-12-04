# Ban giao Round 1 - Pham Cong Bang (Annotator 2)

Nop 5 file XML (CVAT for video 1.1) cho Round 1:

- `cvat_export/teamA_c01_annotator2.xml` (overlap 1, 6 tracks)
- `cvat_export/teamA_c02_annotator2.xml` (overlap 2 theo ban phan cong cu, 4 tracks)
- `cvat_export/teamA_c03_annotator2.xml` (overlap theo `sources.csv`, 15 tracks)
- `cvat_export/teamA_c05_annotator2.xml` (clip rieng c05, 10 tracks)
- `cvat_export/teamA_c06_annotator2.xml` (clip rieng c06, 20 tracks)

Da check bang `code/qc_tracks.py`: 0 loi flicker (`QCV-22`) va 0 loi dut track (`QCV-24`).
C03/c05/c06 dung pre-label SAM3 cua Anh lam nen, loc bot box duoi nguong (< 10px den, < 12px bien), bo bien quang cao o c05 va dien du thuoc tinh theo guideline v0.
Cac buoc tiep theo cho du Round 2: cho XML cua Viet de do IAA v0 du 3 nguoi, hop triage gui form xin guideline v1 roi sua lai overlap clip.
