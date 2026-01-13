import pandas as pd
import re

df = pd.read_csv(r'C:\dev\k_rdi_backtest\data\raw\food_delivery_apps_with_id.csv', low_memory=False)
voc = df[df['score'] <= 2].copy()

print(f"Total VOC reviews: {len(voc):,}")

# 한글 포함 리뷰 확인
korean_reviews = []
english_reviews = []

for text in voc['content'].dropna().head(10000):
    text_str = str(text)
    has_korean = bool(re.search(r'[가-힣]', text_str))
    
    if has_korean:
        korean_reviews.append(text_str)
    else:
        english_reviews.append(text_str)

print(f"\nSample 10,000 reviews:")
print(f"  Korean reviews: {len(korean_reviews):,}")
print(f"  English reviews: {len(english_reviews):,}")

if korean_reviews:
    print("\nSample Korean review:")
    print(korean_reviews[0][:300])
else:
    print("\nNo Korean reviews found")
    print("\nSample English review:")
    print(english_reviews[0][:300])
