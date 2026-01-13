# PowerBI 대시보드 빠른 시작 가이드

## 🚀 5분 안에 시작하기

### 1️⃣ 데이터 불러오기 (2분)

**A. 원본 리뷰 데이터**
```
PowerBI Desktop 실행
→ 데이터 가져오기 → 텍스트/CSV
→ data/raw/food_delivery_apps_with_id.csv
→ 로드 (테이블 이름: Reviews)
```

**B. RDI 점수 데이터**
```
→ 데이터 가져오기 → 텍스트/CSV
→ data/processed/rdi_output.csv
→ 로드 (테이블 이름: RDI_Scores)
```

### 2️⃣ 필수 측정값 생성 (2분)

**모델링 탭 → 새 측정값** 클릭 후 아래 DAX 입력:

```dax
VOC 일별 건수 = CALCULATE(COUNTROWS(Reviews), Reviews[score] <= 2)
```

```dax
RDI 점수 = MAX(RDI_Scores[rdi_score])
```

### 3️⃣ 차트 만들기 (1분)

**A. 콤보 차트 (VOC + RDI)**
```
시각화 → 세로 막대형 및 꺾은선형 차트
→ X축: Reviews[date]
→ 막대: [VOC 일별 건수]
→ 선: [RDI 점수]
```

**B. 계기 차트 (현재 위험도)**
```
시각화 → 계기
→ 값: [최신 RDI 점수]
→ 최소값: 0, 최대값: 100
→ 색상 구간: 0-20(초록), 20-40(노랑), 40-60(주황), 60-100(빨강)
```

**완료!** 🎉

---

## 📚 상세 가이드

### 전체 대시보드 구축
[POWERBI_GUIDE.md](./POWERBI_GUIDE.md) - 완전한 대시보드 구축 가이드:
- 날짜 테이블 생성
- 관계 설정
- 추가 DAX 측정값 (10개)
- 대시보드 레이아웃 예시
- 슬라이서 및 필터 설정

### 계기(게이지) 차트 전문 가이드
[POWERBI_GAUGE_GUIDE.md](./POWERBI_GAUGE_GUIDE.md) - 계기 시각화 완벽 가이드:
- 기본 계기 차트 만들기
- 색상 구간 설정 (4단계 위험도)
- 다중 계기 대시보드
- 위험도 텍스트 표시
- 전일 대비 변화량 표시
- 실시간 업데이트 설정
- 고급 서식 팁

---

## 📁 파일 구조

```
C:\dev\k_rdi_backtest\
├── data\
│   ├── raw\
│   │   ├── food_delivery_apps_with_id.csv  ← 원본 리뷰 (Review_ID 포함)
│   │   └── food_delivery_apps_backup.csv   ← 원본 백업
│   └── processed\
│       └── rdi_output.csv                  ← RDI 점수 (Review_ID, date, rdi_score)
├── generate_rdi_csv_for_powerbi.py         ← CSV 재생성 스크립트
├── POWERBI_GUIDE.md                        ← 상세 가이드
└── README_POWERBI.md                       ← 이 파일
```

---

## 🔄 데이터 업데이트

새 데이터로 CSV를 업데이트하려면:

```bash
python generate_rdi_csv_for_powerbi.py
```

PowerBI에서 **새로 고침** 버튼 클릭

---

## 💡 핵심 포인트

1. **VOC 건수는 PowerBI DAX로 계산** (Python CSV에 포함하지 않음)
2. **RDI 점수만 Python에서 생성** (머신러닝 모델 필요)
3. **원본 리뷰 데이터 필수** (VOC 계산 및 상세 분석용)
4. **Review_ID는 추적용** (RDI CSV와 원본 CSV 모두 포함)

---

**생성일**: 2026-01-13
**모델 성능**: ROC-AUC 0.9439
