import requests
import json

response = requests.get('http://localhost:8001/stocks/INSW/enhanced', timeout=20)
print('Status:', response.status_code)
if response.status_code == 200:
    data = response.json()
    print('\nCompany:', data.get('company_name'))
    print('Sector:', data.get('sector'))
    print('\n--- REAL-TIME DATA ---')
    rt = data.get('realtime_data', {})
    print('Current Price:', rt.get('current_price'))
    print('Change:', rt.get('change'), f"({rt.get('change_pct')}%)")
    print('Volume:', rt.get('volume'))
    
    print('\n--- TECHNICAL INDICATORS ---')
    tech = data.get('technical_indicators', {})
    print('RSI:', tech.get('rsi'))
    print('Above SMA 20:', tech.get('above_sma_20'))
    print('Above SMA 200:', tech.get('above_sma_200'))
    
    print('\n--- NEWS SENTIMENT ---')
    news = data.get('news_sentiment', {})
    print('Sentiment Score:', news.get('sentiment_score'))
    print('Headlines found:', news.get('news_count'))
    headlines = news.get('headlines', [])
    if headlines:
        print('\nTop 2 Headlines:')
        for i, h in enumerate(headlines[:2], 1):
            print(f'{i}. {h.get("title", "N/A")[:70]}')
    
    print('\n--- AI VALIDATION ---')
    val = data.get('validation', {})
    print('Validation Score:', val.get('overall_score'))
    print('Confidence Level:', val.get('confidence_level'))
    print('Recommendation:', val.get('recommendation'))
    print('Strengths:', len(val.get('strengths', [])))
    print('Issues:', len(val.get('issues', [])))
    
    print('\n--- INVESTMENT THESIS ---')
    print(data.get('investment_thesis', '')[:150] + '...')
