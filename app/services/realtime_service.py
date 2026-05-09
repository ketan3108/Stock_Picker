import yfinance as yf
from typing import Dict, Optional
import requests
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


class RealTimeDataService:
    """Service for fetching real-time stock data and news sentiment"""

    @staticmethod
    def get_current_price(ticker: str) -> Optional[Dict]:
        """Get current price and basic info from Yahoo Finance"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="1d")

            if hist.empty:
                return None

            current_price = hist['Close'].iloc[-1]
            prev_close = hist['Close'].iloc[0] if len(hist) > 1 else current_price
            change = current_price - prev_close
            change_pct = (change / prev_close) * 100 if prev_close != 0 else 0

            return {
                "current_price": round(current_price, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
                "volume": int(hist['Volume'].iloc[-1]) if 'Volume' in hist.columns else None,
                "market_cap": info.get('marketCap'),
                "52w_high": info.get('fiftyTwoWeekHigh'),
                "52w_low": info.get('fiftyTwoWeekLow'),
                "avg_volume": info.get('averageVolume'),
                "beta": info.get('beta')
            }
        except Exception as e:
            logger.error(f"Error fetching price for {ticker}: {e}")
            return None

    @staticmethod
    def get_technical_indicators(ticker: str) -> Optional[Dict]:
        """Get technical indicators like RSI, MACD, moving averages"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="6mo")

            if hist.empty:
                return None

            # Simple moving averages
            hist['SMA_20'] = hist['Close'].rolling(window=20).mean()
            hist['SMA_50'] = hist['Close'].rolling(window=50).mean()
            hist['SMA_200'] = hist['Close'].rolling(window=200).mean()

            # RSI calculation (simplified)
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

            current_rsi = rsi.iloc[-1] if not rsi.empty else None
            current_price = hist['Close'].iloc[-1]
            sma_20 = hist['SMA_20'].iloc[-1] if not hist['SMA_20'].empty else None
            sma_50 = hist['SMA_50'].iloc[-1] if not hist['SMA_50'].empty else None
            sma_200 = hist['SMA_200'].iloc[-1] if not hist['SMA_200'].empty else None

            return {
                "rsi": round(current_rsi, 2) if current_rsi else None,
                "above_sma_20": current_price > sma_20 if sma_20 else None,
                "above_sma_50": current_price > sma_50 if sma_50 else None,
                "above_sma_200": current_price > sma_200 if sma_200 else None,
                "sma_20": round(sma_20, 2) if sma_20 else None,
                "sma_50": round(sma_50, 2) if sma_50 else None,
                "sma_200": round(sma_200, 2) if sma_200 else None
            }
        except Exception as e:
            logger.error(f"Error fetching technicals for {ticker}: {e}")
            return None

    @staticmethod
    def get_news_sentiment(ticker: str, limit: int = 5) -> Optional[Dict]:
        """Get recent news and basic sentiment analysis"""
        try:
            stock = yf.Ticker(ticker)
            
            # Try to get news from yfinance
            news = None
            try:
                news = stock.news
            except:
                pass
            
            if not news:
                return {"sentiment_score": 0, "news_count": 0, "headlines": []}

            headlines = []
            sentiment_score = 0
            
            # Process news items
            news_to_process = news[:limit] if isinstance(news, list) else []

            for item in news_to_process:
                if not isinstance(item, dict):
                    continue
                
                # Handle nested content structure from yfinance
                content = item.get('content', item)  # Fallback to item if no content key
                
                # Extract title
                title = (
                    content.get('title') or 
                    item.get('title') or 
                    content.get('headline') or 
                    ''
                )
                
                # Extract URL - try multiple sources
                url = ''
                if isinstance(content.get('clickThroughUrl'), dict):
                    url = content['clickThroughUrl'].get('url', '')
                elif isinstance(content.get('canonicalUrl'), dict):
                    url = content['canonicalUrl'].get('url', '')
                else:
                    url = (
                        item.get('link') or 
                        item.get('url') or 
                        item.get('href') or 
                        ''
                    )
                
                # Extract published date
                published = (
                    content.get('pubDate') or 
                    content.get('displayTime') or 
                    item.get('providerPublishTime') or 
                    item.get('publishedAt') or 
                    item.get('date') or 
                    ''
                )
                
                if title or url:  # Only add if we have at least a title or URL
                    headlines.append({
                        "title": title,
                        "url": url,
                        "published": published
                    })

                    # Sentiment analysis based on keywords in title
                    positive_words = ['up', 'gain', 'rise', 'bull', 'buy', 'strong', 'beat', 'surge', 'jump', 'profit', 'growth', 'outperform', 'earnings beat', 'positive']
                    negative_words = ['down', 'fall', 'drop', 'bear', 'sell', 'weak', 'miss', 'plunge', 'crash', 'loss', 'decline', 'underperform', 'earnings miss', 'negative']

                    title_lower = (title or '').lower()
                    pos_count = sum(1 for word in positive_words if word in title_lower)
                    neg_count = sum(1 for word in negative_words if word in title_lower)

                    sentiment_score += (pos_count - neg_count)

            return {
                "sentiment_score": sentiment_score,
                "news_count": len(headlines),
                "headlines": headlines
            }
        except Exception as e:
            logger.error(f"Error fetching news for {ticker}: {e}")
            return {"sentiment_score": 0, "news_count": 0, "headlines": []}

    @staticmethod
    def get_sector_performance() -> Optional[Dict]:
        """Get sector performance data"""
        try:
            # Get major sector ETFs
            sectors = {
                "Technology": "QQQ",
                "Healthcare": "XLV",
                "Financial": "XLF",
                "Energy": "XLE",
                "Consumer": "XLY",
                "Industrial": "XLI",
                "Materials": "XLB",
                "Utilities": "XLU",
                "Real Estate": "XLRE",
                "Communication": "XLC"
            }

            performance = {}
            for sector_name, etf in sectors.items():
                try:
                    stock = yf.Ticker(etf)
                    hist = stock.history(period="1mo")
                    if not hist.empty:
                        start_price = hist['Close'].iloc[0]
                        end_price = hist['Close'].iloc[-1]
                        change_pct = ((end_price - start_price) / start_price) * 100
                        performance[sector_name] = round(change_pct, 2)
                except:
                    continue

            return performance
        except Exception as e:
            logger.error(f"Error fetching sector performance: {e}")
            return None