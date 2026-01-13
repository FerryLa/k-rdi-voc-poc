"""
VOC 리뷰에서 키워드 추출
- 명사/형용사 추출
- 빈도 계산
- PowerBI Treemap용 CSV 생성
"""

import pandas as pd
from pathlib import Path
from collections import Counter
import re

PROJECT_ROOT = Path(__file__).parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

input_csv = RAW_DIR / "food_delivery_apps_with_id.csv"
output_csv = OUTPUT_DIR / "voc_keywords.csv"

print("=" * 60)
print("VOC 키워드 추출 시작")
print("=" * 60)

# 데이터 로드
print("\n[1/3] 데이터 로드 중...")
df = pd.read_csv(input_csv, low_memory=False)

# VOC 필터링 (평점 2 이하)
voc_df = df[df['score'] <= 2].copy()
print(f"   >> VOC 리뷰 수: {len(voc_df):,}")

# 텍스트 전처리 및 단어 추출
print("\n[2/3] 키워드 추출 중...")
all_words = []

for text in voc_df['content'].dropna():
    # 영어 단어 추출 (2글자 이상, 소문자로 변환)
    words = re.findall(r'\b[a-zA-Z]{2,}\b', str(text).lower())
    all_words.extend(words)

# 빈도 계산
word_counts = Counter(all_words)

# 부정적 키워드 화이트리스트 (VOC 분석에 유의미한 단어들)
negative_keywords = {
    # 직접적인 불만 표현
    'bad', 'worst', 'terrible', 'horrible', 'awful', 'disgusting', 'disappointing',
    'poor', 'pathetic', 'useless', 'worthless', 'unacceptable', 'ridiculous',

    # 문제/오류 관련
    'wrong', 'error', 'issue', 'problem', 'broken', 'failed', 'missing', 'lost',
    'late', 'delayed', 'slow', 'freeze', 'crash', 'bug', 'glitch',

    # 환불/취소 관련
    'refund', 'cancel', 'cancelled', 'chargeback', 'dispute', 'complaint',

    # 부정적 경험
    'never', 'waste', 'scam', 'fraud', 'rude', 'unprofessional', 'disrespectful',
    'cold', 'dirty', 'rotten', 'stale', 'spoiled',

    # 비용/가격 불만
    'overpriced', 'expensive', 'charged', 'fee', 'extra', 'hidden',

    # 서비스 문제
    'ignored', 'unresponsive', 'unhelpful', 'incompetent', 'careless',

    # 배달 관련 문제 (중립적이지만 VOC 맥락에서 중요)
    'delivery', 'driver', 'delivered', 'arrived', 'waiting', 'hour', 'hours',
    'time', 'late', 'early',

    # 음식 관련 문제
    'food', 'order', 'ordered', 'orders', 'restaurant', 'missing', 'incorrect',

    # 앱/서비스 이름 (컨텍스트)
    'uber', 'eats', 'app', 'service', 'customer', 'support',

    # 부정 표현
    'not', 'no', 'nothing', 'none', 'nobody', 'nowhere',
    'dont', 'don', 'doesnt', 'didn', 'cannot', 'cant',

    # 기타 중요 단어
    'money', 'tip', 'account', 'address', 'instructions'
}

# 불용어 제거 (일반적인 영어 단어 - 중립적/긍정적)
stopwords = {
    'the', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
    'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'must',
    'can', 'to', 'of', 'in', 'for', 'on', 'at', 'from', 'by', 'with', 'about',
    'as', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between',
    'and', 'or', 'but', 'if', 'then', 'than', 'when', 'where', 'why', 'how',
    'all', 'each', 'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such',
    'only', 'own', 'same', 'so', 'too', 'very',
    'that', 'this', 'these', 'those', 'it', 'its', 'his', 'her', 'my', 'your',
    'i', 'you', 'he', 'she', 'we', 'they', 'me', 'him', 'them', 'us',
    'am', 'an', 'a',
    # 중립적인 단어들 추가
    'get', 'got', 'use', 'used', 'using', 'just', 'even', 'now', 'out',
    'up', 'back', 'way', 'there', 'one', 'what', 'any', 'still', 'like',
    'because', 'again', 'their', 'which', 'want', 'work', 've', 'know',
    'think', 'go', 'going', 'said', 'say', 'come', 'came', 'see', 'tell',
    'take', 'took', 'make', 'made', 'need', 'needed', 'give', 'gave',
    'look', 'looked', 'find', 'found', 'ask', 'asked', 'try', 'tried'
}

# 부정 키워드만 필터링 (화이트리스트 방식)
filtered_counts = {word: count for word, count in word_counts.items()
                   if word in negative_keywords and word not in stopwords}

# 상위 100개 추출 (PowerBI에서 필터 가능하도록)
top_keywords = sorted(filtered_counts.items(), key=lambda x: x[1], reverse=True)[:100]

# DataFrame 생성
keywords_df = pd.DataFrame(top_keywords, columns=['keyword', 'count'])
keywords_df['rank'] = range(1, len(keywords_df) + 1)

# PowerBI Treemap용: 키워드 + 빈도수 조합 컬럼 추가
keywords_df['keyword_label'] = keywords_df.apply(
    lambda row: f"{row['keyword']} ({row['count']:,})", axis=1
)

print(f"   >> 추출된 유니크 키워드: {len(filtered_counts):,}개")
print(f"   >> 상위 100개 저장")

# CSV 저장
print("\n[3/3] CSV 저장 중...")
keywords_df.to_csv(output_csv, index=False, encoding='utf-8-sig')

print(f"   >> 저장 완료: {output_csv}")

# 상위 30개 미리보기 (Treemap에서 주로 사용할 개수)
print("\n" + "=" * 60)
print("상위 30개 VOC 키워드:")
print("=" * 60)
print(keywords_df.head(30).to_string(index=False))

print("\n" + "=" * 60)
print("완료! PowerBI에서 이 파일을 불러오세요:")
print(f"   {output_csv}")
print("=" * 60)
print("\nPowerBI Treemap 설정:")
print("1. 데이터 가져오기 → voc_keywords.csv")
print("2. 시각화 → Treemap")
print("3. 그룹: voc_keywords[keyword]")
print("4. 값: voc_keywords[count]")
print("5. 필터: voc_keywords[rank] <= 15 (상위 15개만)")
print("=" * 60)
