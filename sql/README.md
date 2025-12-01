# sql 디렉터리

DB에서 K-RDI 백테스트에 필요한 **일별 집계 데이터를 추출하기 위한 SQL 스크립트**를 보관합니다.

## 예시 파일

- `extract_voc_daily.sql`  
  - 일자별 VOC 건수 집계 쿼리  
  - 출력 컬럼 예시: `date`, `voc_cnt`

- `extract_orders_daily.sql`  
  - 일자별 주문/취소/환불 집계 쿼리  
  - 출력 컬럼 예시: `date`, `order_cnt`, `cancel_cnt`, `refund_cnt`, ...

- `extract_daily_merged_view.sql` (선택)  
  - VOC/주문 등 여러 소스를 하나의 뷰/테이블로 합치는 쿼리

## 사용 방법

1. 이 디렉터리의 `.sql` 파일을 DB 툴(쿼리 에디터)에서 실행합니다.
2. 결과를 CSV로 Export하여 `data/raw/`에 저장합니다.
3. 추출 기준 기간(예: 2024-01-01 ~ 2024-11-30)은 쿼리 내 주석으로 남겨둡니다.