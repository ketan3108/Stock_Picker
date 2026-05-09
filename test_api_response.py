import requests

response = requests.get('http://localhost:8001/stocks/INSW/news-sentiment', timeout=15)
print('Status:', response.status_code)
print('Response JSON:')
import json
data = response.json()
print(json.dumps(data, indent=2))
