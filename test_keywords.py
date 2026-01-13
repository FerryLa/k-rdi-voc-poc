import pandas as pd
import re
from collections import Counter

df = pd.read_csv(r'C:\dev\k_rdi_backtest\data\raw\food_delivery_apps_with_id.csv', low_memory=False)
voc = df[df['score'] <= 2].copy()

print(f"VOC count: {len(voc):,}")
print(f"\nSample review:")
sample_text = voc['content'].dropna().iloc[0]
print(sample_text[:200])

words = re.findall(r'[가-힣]{2,}', sample_text)
print(f"\nExtracted words: {words[:20]}")
print(f"Total words: {len(words)}")

# 전체 키워드 추출
all_words = []
for text in voc['content'].dropna().head(1000):  # 샘플 1000개만
    words = re.findall(r'[가-힣]{2,}', str(text))
    all_words.extend(words)

counter = Counter(all_words)
print(f"\nTotal unique words: {len(counter)}")
print(f"\nTop 20 keywords:")
for word, count in counter.most_common(20):
    print(f"{word}: {count}")
