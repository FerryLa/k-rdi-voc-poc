# src/etl 디렉터리

K-RDI 백테스트에 필요한 데이터를 자동으로 추출/가공하기 위한 **ETL(Extract-Transform-Load) 스크립트**를 보관합니다.

## 예시 파일

- `export_daily_metrics.py`  
  - `sql/` 디렉터리의 SQL 파일을 읽어 DB에서 쿼리를 실행하고,  
    결과를 `data/raw/`에 CSV로 저장하는 스크립트.

- `build_interim_daily.py`  
  - `data/raw/`의 여러 CSV를 읽어 병합/정리하고,  
    `data/interim/daily_merged.csv`를 생성하는 스크립트.

- `build_processed_with_labels.py`  
  - `data/interim/daily_merged.csv`를 기반으로 K-RDI 계산, 라벨링을 수행하고,  
    `data/processed/daily_with_label.csv`를 생성하는 스크립트.

## 규칙

- 각 스크립트는 **입력 파일, 출력 파일, 사용한 SQL/설정**을 주석으로 명시합니다.
- 노트북에서 검증된 로직을 옮겨와 재현 가능하도록 유지합니다.
