import yfinance as yf
import json

ticker = 'INSW'
stock = yf.Ticker(ticker)

try:
    news = stock.news
    if news:
        print('News found:', len(news))
        item = news[0]
        
        # Check structure
        print('\nItem keys:', list(item.keys()))
        
        if 'content' in item:
            content = item['content']
            print('\nContent keys:', list(content.keys()))
            
            title = content.get('title')
            print('\nTitle:', title)
            
            # Check URL variations
            if 'clickThroughUrl' in content:
                print('Click URL:', content['clickThroughUrl'].get('url'))
            if 'canonicalUrl' in content:
                print('Canonical URL:', content['canonicalUrl'].get('url'))
                
            print('\nPubDate:', content.get('pubDate'))
        else:
            print('\nNo content key found in item')
            print('Full item:', json.dumps(item, indent=2, default=str)[:500])
    else:
        print('No news found')
except Exception as e:
    print('Error:', e)
