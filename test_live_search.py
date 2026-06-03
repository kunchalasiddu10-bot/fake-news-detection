import sys
sys.path.insert(0, '.')
from backend.live_search import search_live_news

results = search_live_news("fake news misinformation")
print(f"Results found: {len(results)}")
for i, r in enumerate(results):
    print(f"\n{i+1}. {r['title']}")
    print(f"   Source: {r['source']}")
    print(f"   Engine: {r['search_engine']}")
    print(f"   URL: {r['url'][:80]}")
