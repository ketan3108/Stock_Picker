import requests
import time

time.sleep(2)

try:
    response = requests.get('http://localhost:8001/stocks/INSW/news-sentiment', timeout=15)
    print('Status:', response.status_code)
    if response.status_code == 200:
        data = response.json()
        print('Sentiment score:', data.get('sentiment_score'))
        print('News count:', data.get('news_count'))
        print('\nHeadlines:')
        for i, headline in enumerate(data.get('headlines', [])[:3], 1):
            title = headline.get('title', 'N/A')[:80]
            url = headline.get('url', 'N/A')[:70]
            published = headline.get('published', 'N/A')
            print(f'\n{i}. {title}')
            print(f'   URL: {url}')
            print(f'   Date: {str(published)[:30]}')
    else:
        print('Response:', response.text[:300])
except Exception as e:
    print('Error:', str(e))
