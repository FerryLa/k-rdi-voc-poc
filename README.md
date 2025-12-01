## 실행 환경

- Python 3.10+
- Jupyter Notebook or Jupyter Lab
- 주요 라이브러리: pandas, numpy, scikit-learn, matplotlib, sqlalchemy


# VOC 기반 7일 RDI (Risk Detection Index) PoC

리뷰/VOC 데이터를 활용하여 **향후 7일 이내 VOC 폭발 위험**을 예측하는 RDI(Risk Detection Index) PoC 프로젝트입니다.  
과거 VOC 패턴을 입력으로 하고, 특정 일자의 "7일 이내 VOC 폭발 여부"를 라벨로 두어, 날짜별 위험도를 0~100 점수로 산출합니다.

---

## 1. 프로젝트 개요

### 1.1 문제 정의

- 목표:
  - 리뷰/VOC 데이터만으로 향후 7일 이내 **VOC 폭발(이상 급증)** 여부를 조기에 감지하는 지수를 만든다.
  - 운영/CS 팀이 한정된 리소스로 **리스크가 높은 날짜를 우선 대응**할 수 있도록 돕는다.
- 접근 방식:
  1. VOC 정의: `rating <= 2` 인 리뷰를 불만(VOC)으로 간주
  2. 일별 VOC 건수 집계
  3. 히스토리 기준 **상위 10%**를 "VOC 폭발"로 정의
  4. 각 날짜 기준, 향후 7일 안에 폭발이 한 번이라도 있으면 `label_7d = 1` 로 라벨링
  5. 과거 VOC 패턴을 피처로 하는 이진 분류 모델 학습
  6. 예측 확률을 0~100 구간 **RDI score**로 변환

---

## 2. 데이터

### 2.1 데이터 소스

- Kaggle: *Food Delivery Apps Reviews*  
  - URL: https://www.kaggle.com/datasets/skamlo/food-delivery-apps-reviews
- 주요 컬럼 예시:
  - `review_date` : 리뷰 날짜
  - `rating`      : 평점 (1~5)
  - `review_text` : 리뷰 텍스트
  - `channel`     : 앱/플랫폼 정보 (있을 경우)

### 2.2 VOC 정의

- VOC(불만 리뷰): `rating <= 2`
- 전체 리뷰 중 VOC 비율: 약 34% 수준 (데이터셋 기준, 상세 값은 노트북 참고)

---

## 3. 방법론

### 3.1 라벨(label_7d) 정의

1. 일별 VOC 건수 집계: `voc_cnt`
2. 전체 기간에 대해 `voc_cnt` 상위 10%에 해당하는 threshold 계산
3. 각 날짜 t에 대해:
   - t+1 ~ t+7 동안 `voc_cnt > threshold` 인 날이 1일 이상 존재 → `label_7d = 1`
   - 그렇지 않으면 `label_7d = 0`

### 3.2 피처 설계

각 날짜 t에 대해, 과거 데이터만을 사용하여 다음 피처를 생성했습니다.

- `voc_7d_sum_past`  : t 기준 **직전 7일** VOC 합계
- `voc_30d_sum_past` : t 기준 **직전 30일** VOC 합계
- `voc_7d_30d_ratio` : `voc_7d_sum_past / (voc_30d_sum_past + ε)`  
  → 최근 7일이 평소 30일 대비 얼마나 뜨거운지 나타내는 비율
- `dow`              : 요일 (0=월요일, …, 6=일요일)

모든 피처는 미래 정보가 포함되지 않도록, 날짜 t 이전 데이터만 사용하도록 `rolling` + `shift(1)` 로 생성했습니다.

### 3.3 모델링

- 알고리즘: `LogisticRegression` (scikit-learn, `max_iter=1000`)
- 학습/평가 분리:
  - `TRAIN_CUT_DATE` (예: `"2020-01-01"`) 이전 구간 → train
  - 이후 구간 → test
  - 시간 순서를 유지하는 **시간 분할(Time-based split)** 방식
- 출력:
  - `prob_7d_risk`: 해당 날짜가 `label_7d = 1`일 확률
  - `RDI score`   : `prob_7d_risk * 100` (0~100 스케일)

---

## 4. 성능 및 백테스트 결과

### 4.1 ROC-AUC

- 테스트 구간 ROC-AUC: **약 0.94**
- 해석:
  - 무작위로 뽑은 폭발일(라벨=1)과 비폭발일(라벨=0) 쌍에 대해,
  - 약 94% 확률로 **폭발일이 더 높은 위험 점수**를 받는다는 의미

### 4.2 임계값 0.5 기준 분류 성능

- 예시 (테스트 구간):
  - 클래스 1(label_7d=1)에 대해:
    - Precision: 약 0.50
    - Recall:    약 0.86
- 코멘트:
  - 알람을 울렸을 때 두 번 중 한 번은 실제 폭발이었고,
  - 실제 폭발의 약 86%를 잡아내는 비교적 공격적인 설정

### 4.3 RDI 상위 구간별 Hit Rate

- 전체 일자 기준 폭발 발생률(베이스라인): 약 0.15
- RDI 상위 10% 구간에서 폭발 발생률: 약 0.82
- 해석:
  - 전체 대비 약 5배 이상 높은 밀도로 리스크가 집중되는 구간을 찾아낼 수 있음
  - 상위 5%, 10%, 20% 등 구간을 조정하여,
    **“알람 개수 vs 적중률” 트레이드오프**를 조정 가능

---

## 5. 프로젝트 구조

```text
.
├─ config.py               # 경로 및 공통 설정
├─ README.md               # 프로젝트 설명
├─ notebooks/
│    └─ 01_label_definition.ipynb    # 백테스트용 VOC 기반 7일 RDI
├─ data/
│    ├─ raw/               # 원본 데이터 (Git에는 올리지 않음)
│    └─ processed/         # (미구현) 전처리/집계된 중간 산출물
├─ models/                 # (미구현) 학습된 모델/파라미터 (옵션)
└─ reports/
     └─ figures/           # (미구현) ROC, VOC/RDI 타임시리즈 등 시각화 결과
```

## 6. venv 설치 및 실행 방법

```bash
# 1) 가상환경 생성 (선택)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

# 2) 라이브러리 설치
pip install -r requirements.txt

# 3) Jupyter 실행
jupyter notebook
# 또는
# jupyter lab

