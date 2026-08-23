"""
Cu(II)-glycine 침전 사진에서 상대 탁도지수(TI)를 일괄 계산하는 스크립트

핵심 원리
1) 시료 뒤의 검정/흰색 수평 줄무늬가 시료를 통과하면서 얼마나 흐려지는지 계산한다.
2) 고정 촬영 조건을 전제로, 시료 ROI의 행별 평균 밝기에서 밝은 줄과 어두운 줄의 평균을 구한다.
3) Contrast C = (IW - IB) / (IW + IB)
4) 조명 변화 보정을 위해 시료 바깥의 배경 ROI에서도 같은 방식으로 C_bg를 구한다.
5) corrected_C = C_sample / C_bg
6) 각 실험조건의 '침전이 없는 기준 사진'의 corrected_C0를 이용해
   TI = 1 - corrected_C / corrected_C0

사용 전:
- 모든 사진은 같은 위치/거리/노출/화이트밸런스로 촬영.
- sample_roi와 background_roi 좌표를 첫 사진에 맞춰 한 번만 지정.
- 수평 줄무늬가 ROI 안에 여러 줄 포함되게 지정.
- 파일명에 실험조건을 넣어두는 것을 권장.
"""

from pathlib import Path
import cv2
import numpy as np
import pandas as pd

IMAGE_DIR = Path("images")
OUTPUT_CSV = "turbidity_results.csv"

# 좌표 형식: (x1, y1, x2, y2)
# 실제 사진 한 장을 열어 픽셀 좌표에 맞게 수정
sample_roi = (250, 180, 520, 450)
background_roi = (560, 180, 800, 450)

# 각 그룹의 기준 사진 파일명.
# 예: Gly/Cu=0,1,2,4의 낮은 pH 무침전 사진을 각각 지정.
reference_files = {
    "G0": "E1_G0_R1_UP_pH4.80.jpg",
    "G1": "E1_G1_R1_UP_pH6.20.jpg",
    "G2": "E1_G2_R1_UP_pH6.80.jpg",
    "G4": "E1_G4_R1_UP_pH7.60.jpg",
}

def crop(img, roi):
    x1, y1, x2, y2 = roi
    return img[y1:y2, x1:x2]

def stripe_contrast(gray_roi, q=0.30):
    # 수평 줄무늬이므로 각 행의 평균 밝기를 이용
    row_mean = gray_roi.mean(axis=1)

    # 반사광/극단값 영향을 줄이기 위해 분위수 기반으로 밝은/어두운 줄 선택
    low_cut = np.quantile(row_mean, q)
    high_cut = np.quantile(row_mean, 1-q)

    dark_rows = row_mean[row_mean <= low_cut]
    bright_rows = row_mean[row_mean >= high_cut]

    IB = float(dark_rows.mean())
    IW = float(bright_rows.mean())

    C = (IW - IB) / (IW + IB + 1e-12)
    return IW, IB, C

def analyze_one(path):
    img = cv2.imread(str(path))
    if img is None:
        raise ValueError(f"이미지를 읽을 수 없음: {path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    s = crop(gray, sample_roi)
    b = crop(gray, background_roi)

    IW_s, IB_s, C_s = stripe_contrast(s)
    IW_b, IB_b, C_b = stripe_contrast(b)

    corrected_C = C_s / (C_b + 1e-12)

    return {
        "filename": path.name,
        "IW_sample": IW_s,
        "IB_sample": IB_s,
        "C_sample": C_s,
        "C_background": C_b,
        "corrected_C": corrected_C,
    }

# 모든 사진 분석
rows = []
for p in sorted(IMAGE_DIR.glob("*")):
    if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".tif", ".tiff"]:
        rows.append(analyze_one(p))

df = pd.DataFrame(rows)

# 파일명에서 Gly/Cu 그룹 자동 인식
def get_group(name):
    for g in ["G0", "G1", "G2", "G4"]:
        if f"_{g}_" in name:
            return g
    return None

df["group"] = df["filename"].apply(get_group)

# 각 그룹 기준 corrected_C0 계산
ref_c0 = {}
for g, fname in reference_files.items():
    hit = df.loc[df["filename"] == fname, "corrected_C"]
    if len(hit) == 0:
        print(f"[경고] 기준 사진 없음: {fname}")
    else:
        ref_c0[g] = float(hit.iloc[0])

def calc_ti(row):
    g = row["group"]
    if g not in ref_c0:
        return np.nan
    return 1 - row["corrected_C"] / ref_c0[g]

df["TI"] = df.apply(calc_ti, axis=1)

df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
print(df[["filename", "group", "C_sample", "C_background", "corrected_C", "TI"]])
print(f"\n저장 완료: {OUTPUT_CSV}")
