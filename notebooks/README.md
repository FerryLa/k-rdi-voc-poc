# notebooks 디렉터리

K-RDI 백테스트와 관련된 **Jupyter Notebook** 파일을 저장하는 디렉터리입니다.

## 노트북 네이밍 규칙 (예시)

- `01_label_definition.ipynb`  
  - 라벨 정의, VOC 상위 10% 기준 계산, `label_7d` 생성 등

- `02_rdi_calculation.ipynb`  
  - K-RDI 계산 로직 구현, 일별 지수 생성

- `03_backtest_analysis.ipynb`  
  - K-RDI와 라벨(`label_7d`) 간의 관계 분석  
  - Lift, Precision, Recall, 시계열 그래프 등

- `99_sandbox_*.ipynb`  
  - 실험용/임시 코드용 노트북 (정리 전 단계)

## 규칙

- 데이터 경로는 프로젝트 루트 기준 상대 경로를 사용합니다.  
  예: `../data/raw/voc_daily.csv`
- 분석에 사용한 주요 노트북은 README 또는 주석에 간단한 설명을 남깁니다.
