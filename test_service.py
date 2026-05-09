import sys
sys.path.insert(0, '.')

from app.services.realtime_service import RealTimeDataService

result = RealTimeDataService.get_news_sentiment('INSW', limit=3)
print('Result:', result)
print('\nHeadlines:')
for i, h in enumerate(result['headlines'], 1):
    print(f'\n{i}. Title: {h.get("title", "N/A")[:60]}')
    print(f'   URL: {h.get("url", "N/A")[:60]}')
    print(f'   Date: {h.get("published", "N/A")[:30]}')
