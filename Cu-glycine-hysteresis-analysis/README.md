# Cu(II)-Glycine Hysteresis Image Analysis

Cu(II)-glycine 착화-침전 경쟁계의 pH 변화에 따른 상대 탁도지수(TI)를 계산하기 위한 Python/OpenCV 분석 코드이다.

## 주요 기능

- 검정/흰색 줄무늬 배경의 대비 계산
- 시료 바깥 배경 대비를 이용한 조명 변화 보정
- 상대 탁도지수(TI) 계산
- 여러 이미지의 일괄 처리
- CSV 결과 저장

## 분석 원리

시료 영역에서 밝은 줄과 어두운 줄의 평균 밝기를 각각 IW, IB로 두고 다음과 같이 대비 C를 계산한다.

C = (IW - IB) / (IW + IB)

촬영 조건의 미세한 변화를 보정하기 위해 시료 바깥 배경의 대비 C_background를 계산하고,

corrected_C = C_sample / C_background

으로 보정한다.

각 Gly/Cu 조건의 침전이 거의 없는 기준 사진의 보정 대비를 C0로 두고,

TI = 1 - corrected_C / C0

로 상대 탁도지수를 계산한다.

## 사용 라이브러리

- Python 3
- OpenCV
- NumPy
- pandas

설치 예시:

```bash
pip install opencv-python numpy pandas
```

## 사용 방법

1. 분석할 사진을 `images` 폴더에 넣는다.
2. `image_analysis_opencv.py`에서 `sample_roi`와 `background_roi`를 실제 사진에 맞게 지정한다.
3. `reference_files`에 각 Gly/Cu 조건의 기준 사진 파일명을 입력한다.
4. 다음 명령으로 실행한다.

```bash
python image_analysis_opencv.py
```

5. 분석 결과는 `turbidity_results.csv`로 저장된다.

## 권장 파일명 예시

- `E1_G0_R1_UP_pH4.80.jpg`
- `E1_G2_R2_DOWN_pH8.05.jpg`

여기서 `G0`, `G1`, `G2`, `G4`는 각각 Gly/Cu 몰수 비 0, 1, 2, 4를 의미한다.

## 주의사항

이 코드에서 계산하는 TI는 표준 탁도계의 NTU와 같은 절대 탁도값이 아니라, 동일한 촬영 조건에서 시료 간 상대적인 혼탁도를 비교하기 위한 영상 기반 지표이다.
