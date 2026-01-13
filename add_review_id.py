"""
기존 CSV 파일에 Review_ID 컬럼 추가
- 원본 파일을 백업하고 Review_ID를 추가한 새 파일 생성
"""

import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

input_csv = RAW_DIR / "food_delivery_apps.csv"
output_csv = RAW_DIR / "food_delivery_apps_with_id.csv"
backup_csv = RAW_DIR / "food_delivery_apps_backup.csv"

print("=" * 60)
print("기존 CSV 파일에 Review_ID 추가")
print("=" * 60)

# 백업 생성
print(f"\n[1/3] 원본 파일 백업 중...")
if not backup_csv.exists():
    import shutil
    shutil.copy2(input_csv, backup_csv)
    print(f"   >> 백업 완료: {backup_csv}")
else:
    print(f"   >> 백업 파일이 이미 존재합니다: {backup_csv}")

# CSV 읽기
print(f"\n[2/3] CSV 파일 로드 중...")
df = pd.read_csv(input_csv, low_memory=False)
print(f"   >> 로드 완료: {len(df):,}개 레코드")

# Review_ID 추가 (1부터 시작하는 순차 번호)
print(f"\n[3/3] Review_ID 추가 중...")
df.insert(0, 'Review_ID', range(1, len(df) + 1))

# 새 파일로 저장
df.to_csv(output_csv, index=False, encoding="utf-8-sig")

print(f"   >> Review_ID 추가 완료")
print(f"   >> 저장 위치: {output_csv}")

# 샘플 확인
print("\n" + "=" * 60)
print("샘플 데이터 (첫 3개):")
print("=" * 60)
print(df[['Review_ID', 'date', 'score']].head(3).to_string(index=False))

print("\n" + "=" * 60)
print("✓ 완료!")
print(f"   원본: {input_csv}")
print(f"   백업: {backup_csv}")
print(f"   출력: {output_csv}")
print("=" * 60)
