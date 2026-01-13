"""
PowerBI용 RDI CSV 생성 스크립트
- 노트북에서 학습된 모델을 재현
- 예측 확률(prob_7d_risk)을 100점 척도로 변환하여 RDI 점수 생성
- date, rdi_score, voc_cnt를 포함한 CSV 파일 출력
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# ===== 경로 설정 =====
PROJECT_ROOT = Path(__file__).parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

# 출력 디렉토리가 없으면 생성
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

csv_path = RAW_DIR / "food_delivery_apps.csv"
output_csv = OUTPUT_DIR / "rdi_output.csv"

print("=" * 60)
print("PowerBI용 RDI CSV 생성 시작")
print("=" * 60)

# ===== 1. 데이터 로드 및 전처리 =====
print("\n[1/6] 데이터 로드 중...")
df = pd.read_csv(csv_path, low_memory=False)

# 컬럼명 표준화
col_rename = {
    "date": "review_datetime",
    "content": "review_text",
    "score": "rating",
    "userName": "user_name",
    "app": "channel",
    "platform": "platform",
    "replyContent": "reply_text",
    "repliedDate": "reply_datetime",
    "appVersion": "app_version",
}
df = df.rename(columns={k: v for k, v in col_rename.items() if k in df.columns})

# 리뷰 시간 → 날짜
df["review_datetime"] = pd.to_datetime(df["review_datetime"], errors="coerce")
df["review_date"] = df["review_datetime"].dt.date

# 필요한 컬럼만 남기기
needed = ["review_date", "review_text", "rating"]
df_clean = df.dropna(subset=needed)
df_clean = df_clean.sort_values("review_date").reset_index(drop=True)

print(f"   >> 전체 리뷰 수: {len(df_clean):,}")

# ===== 2. VOC 정의 및 일별 집계 =====
print("\n[2/6] VOC 정의 및 일별 집계 중...")
VOC_RATING_MAX = 2

# VOC 필터링
df_clean["review_date"] = pd.to_datetime(df_clean["review_date"], errors="coerce")
df_voc = df_clean[df_clean["rating"] <= VOC_RATING_MAX].copy()
df_voc["date"] = df_voc["review_date"].dt.normalize()

# 일별 VOC 건수 집계
voc_daily = (
    df_voc
    .groupby("date")
    .size()
    .reset_index(name="voc_cnt")
    .sort_values("date")
    .reset_index(drop=True)
)

# 연속 시계열로 변환 (빠진 날짜는 0으로 채움)
voc_daily_full = (
    voc_daily
    .set_index("date")
    .asfreq("D", fill_value=0)
    .reset_index()
)

print(f"   >> VOC 리뷰 수: {len(df_voc):,}")
print(f"   >> 분석 기간: {voc_daily_full['date'].min().date()} ~ {voc_daily_full['date'].max().date()}")
print(f"   >> 전체 일수: {len(voc_daily_full):,}일")

# ===== 3. 라벨링 (향후 7일 이내 VOC 폭발 여부) =====
print("\n[3/6] 라벨링 중 (향후 7일 이내 VOC 폭발 여부)...")
PCT_CUTOFF = 0.9
voc_threshold = voc_daily_full["voc_cnt"].quantile(PCT_CUTOFF)

values = voc_daily_full["voc_cnt"].to_numpy()
n = len(values)
labels = np.zeros(n, dtype=int)

for i in range(n):
    future_window = values[i+1 : min(i+8, n)]
    if len(future_window) > 0 and (future_window > voc_threshold).any():
        labels[i] = 1
    else:
        labels[i] = 0

voc_daily_full["label_7d"] = labels
print(f"   >> VOC 폭발 임계값 (상위 10%): {voc_threshold:.0f}건")
print(f"   >> 라벨 분포: 정상 {(labels==0).sum():,}일, 위험 {(labels==1).sum():,}일")

# ===== 4. 피처 엔지니어링 =====
print("\n[4/6] 피처 엔지니어링 중...")
df = voc_daily_full.copy()
df = df.sort_values("date").set_index("date")

# 과거 7일 / 30일 합
df["voc_7d_sum_past"]  = df["voc_cnt"].rolling(window=7,  min_periods=1).sum().shift(1)
df["voc_30d_sum_past"] = df["voc_cnt"].rolling(window=30, min_periods=1).sum().shift(1)

# 비율
df["voc_7d_30d_ratio"] = df["voc_7d_sum_past"] / (df["voc_30d_sum_past"] + 1e-6)

# 요일
df["dow"] = df.index.dayofweek

# NaN 제거
df = df.dropna(subset=["voc_7d_sum_past", "voc_30d_sum_past", "label_7d"])
df = df.reset_index()

print(f"   >> 피처 생성 완료 (유효 데이터: {len(df):,}일)")

# ===== 5. 모델 학습 및 예측 =====
print("\n[5/6] 모델 학습 및 RDI 점수 계산 중...")
cut_date = pd.to_datetime("2020-01-01")

train = df[df["date"] <  cut_date].copy()
test  = df[df["date"] >= cut_date].copy()

feature_cols = ["voc_7d_sum_past", "voc_30d_sum_past", "voc_7d_30d_ratio", "dow"]

X_train = train[feature_cols]
y_train = train["label_7d"]

X_test  = test[feature_cols]
y_test  = test["label_7d"]

# RandomForest 모델 + 피처 스케일링
from sklearn.metrics import roc_auc_score

# 피처 스케일링
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# RandomForest 모델
model = RandomForestClassifier(
    n_estimators=100,
    max_depth=10,
    min_samples_split=10,
    min_samples_leaf=5,
    random_state=42,
    n_jobs=-1  # 병렬 처리로 속도 향상
)

model.fit(X_train_scaled, y_train)

# 전체 데이터 스케일링 및 예측
X_all = df[feature_cols]
X_all_scaled = scaler.transform(X_all)
df["prob_7d_risk"] = model.predict_proba(X_all_scaled)[:, 1]

# RDI 점수 계산 (0~100 척도, 소수점 1자리)
df["rdi_score"] = (df["prob_7d_risk"] * 100).round(1)

# ROC-AUC 계산
auc = roc_auc_score(y_test, model.predict_proba(X_test_scaled)[:, 1])
print(f"   >> 모델 학습 완료")
print(f"   >> Train 기간: {train['date'].min().date()} ~ {train['date'].max().date()}")
print(f"   >> Test 기간: {test['date'].min().date()} ~ {test['date'].max().date()}")
print(f"   >> Test ROC-AUC: {auc:.4f}")

# ===== 6. PowerBI용 CSV 저장 =====
print("\n[6/6] PowerBI용 CSV 저장 중...")

# 필요한 컬럼만 선택 (voc_cnt는 PowerBI DAX로 계산 가능)
output_df = df[["date", "rdi_score"]].copy()

# Review_ID 추가 (날짜별 데이터이므로 1부터 순차 번호)
output_df.insert(0, 'Review_ID', range(1, len(output_df) + 1))

# date를 문자열로 변환 (PowerBI에서 인식하기 쉽게)
output_df["date"] = output_df["date"].dt.strftime("%Y-%m-%d")

# CSV 저장
output_df.to_csv(output_csv, index=False, encoding="utf-8-sig")

print(f"   >> CSV 저장 완료: {output_csv}")
print(f"   >> 총 {len(output_df):,}개 레코드")

# RDI 점수 분포 확인
unique_count = output_df["rdi_score"].nunique()
sample_scores = sorted(output_df["rdi_score"].unique())[:20]
print(f"\n>> 유니크 RDI 점수 개수: {unique_count}")
print(f">> RDI 점수 샘플 (정렬): {sample_scores}")

# 샘플 데이터 출력
print("\n" + "=" * 60)
print("샘플 데이터 (최근 10일):")
print("=" * 60)
print(output_df.tail(10).to_string(index=False))

print("\n" + "=" * 60)
print("통계 정보:")
print("=" * 60)
print(f"RDI 점수 범위: {output_df['rdi_score'].min():.1f} ~ {output_df['rdi_score'].max():.1f}")
print(f"RDI 점수 평균: {output_df['rdi_score'].mean():.1f}")
print("\n참고: VOC 건수는 PowerBI에서 원본 리뷰 데이터로부터 DAX로 계산하세요.")

print("\n" + "=" * 60)
print(">> 완료! PowerBI에서 아래 파일을 불러오세요:")
print(f"   {output_csv}")
print("=" * 60)
