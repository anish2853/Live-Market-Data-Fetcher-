"""NewsAgent - Fetches and analyzes news sentiment."""
import aiohttp
import asyncio
from typing import List, Dict, Any, Optional
import logging
from textblob import TextBlob
from datetime import datetime, timedelta
from utils.database import Database
from utils.logger import setup_logger
from config import FINNHUB_API_KEY, NEWSAPI_KEY

logger = setup_logger("NewsAgent")


class NewsAgent:
    """Agent for fetching and analyzing news sentiment."""
    
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
        self.finnhub_key = FINNHUB_API_KEY
        self.newsapi_key = NEWSAPI_KEY
        logger.debug("NewsAgent initialized")
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text using TextBlob.
        
        Returns:
            Dictionary with sentiment score and label
        """
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1 to 1
            
            # Convert to 0-100 score
            score = (polarity + 1) * 50
            
            if polarity > 0.1:
                sentiment = "positive"
            elif polarity < -0.1:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            return {
                'sentiment': sentiment,
                'score': round(score, 2),
                'polarity': round(polarity, 3)
            }
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {str(e)}")
            return {
                'sentiment': 'neutral',
                'score': 50.0,
                'polarity': 0.0
            }
    
    async def fetch_finnhub_news(self, ticker: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch news from Finnhub API."""
        if not self.finnhub_key:
            logger.warning("Finnhub API key not configured")
            return []
        
        try:
            url = f"https://finnhub.io/api/v1/company-news"
            params = {
                'symbol': ticker,
                'from': (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
                'to': datetime.now().strftime('%Y-%m-%d'),
                'token': self.finnhub_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        news_items = []
                        
                        for item in data[:limit]:
                            sentiment = self.analyze_sentiment(item.get('summary', item.get('headline', '')))
                            news_items.append({
                                'title': item.get('headline', ''),
                                'source': item.get('source', ''),
                                'summary': item.get('summary', ''),
                                'url': item.get('url', ''),
                                'datetime': item.get('datetime', 0),
                                'sentiment': sentiment['sentiment'],
                                'sentiment_score': sentiment['score']
                            })
                        
                        logger.info(f"Fetched {len(news_items)} news items from Finnhub for {ticker}")
                        return news_items
                    else:
                        logger.warning(f"Finnhub API returned status {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching Finnhub news: {str(e)}")
            return []
    
    async def fetch_newsapi_news(self, ticker: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch news from NewsAPI."""
        if not self.newsapi_key:
            logger.warning("NewsAPI key not configured")
            return []
        
        try:
            # NewsAPI requires company name, so we'll search by ticker
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': ticker,
                'sortBy': 'publishedAt',
                'pageSize': limit,
                'apiKey': self.newsapi_key,
                'language': 'en'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        news_items = []
                        
                        for article in data.get('articles', [])[:limit]:
                            text = f"{article.get('title', '')} {article.get('description', '')}"
                            sentiment = self.analyze_sentiment(text)
                            
                            news_items.append({
                                'title': article.get('title', ''),
                                'source': article.get('source', {}).get('name', ''),
                                'summary': article.get('description', ''),
                                'url': article.get('url', ''),
                                'publishedAt': article.get('publishedAt', ''),
                                'sentiment': sentiment['sentiment'],
                                'sentiment_score': sentiment['score']
                            })
                        
                        logger.info(f"Fetched {len(news_items)} news items from NewsAPI for {ticker}")
                        return news_items
                    else:
                        logger.warning(f"NewsAPI returned status {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching NewsAPI news: {str(e)}")
            return []
    
    async def fetch_yahoo_news(self, ticker: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch news from Yahoo Finance (fallback method)."""
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            news = stock.news
            
            news_items = []
            for item in news[:limit]:
                text = f"{item.get('title', '')} {item.get('summary', '')}"
                sentiment = self.analyze_sentiment(text)
                
                news_items.append({
                    'title': item.get('title', ''),
                    'source': item.get('publisher', ''),
                    'summary': item.get('summary', ''),
                    'url': item.get('link', ''),
                    'publishedAt': datetime.fromtimestamp(item.get('providerPublishTime', 0)).isoformat() if item.get('providerPublishTime') else '',
                    'sentiment': sentiment['sentiment'],
                    'sentiment_score': sentiment['score']
                })
            
            logger.info(f"Fetched {len(news_items)} news items from Yahoo Finance for {ticker}")
            return news_items
            
        except Exception as e:
            logger.error(f"Error fetching Yahoo Finance news: {str(e)}")
            return []
    
    async def fetch_news(self, ticker: str, limit: int = 10, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Fetch news for a ticker from multiple sources.
        
        Args:
            ticker: Stock ticker symbol
            limit: Maximum number of news items to return
            use_cache: Whether to check cache first
            
        Returns:
            List of news items with sentiment analysis
        """
        ticker = ticker.upper()
        logger.debug(f"Fetching news for {ticker}")
        
        # Check cache
        if use_cache:
            cached = self.db.get_cached_news(ticker)
            if cached:
                logger.debug(f"Using cached news for {ticker}")
                return cached[:limit]
        
        # Try multiple sources
        news_items = []
        
        # Try Finnhub first
        if self.finnhub_key:
            news_items = await self.fetch_finnhub_news(ticker, limit)
        
        # Fallback to NewsAPI
        if not news_items and self.newsapi_key:
            news_items = await self.fetch_newsapi_news(ticker, limit)
        
        # Fallback to Yahoo Finance
        if not news_items:
            news_items = await self.fetch_yahoo_news(ticker, limit)
        
        # Calculate overall sentiment
        if news_items:
            avg_sentiment_score = sum(item['sentiment_score'] for item in news_items) / len(news_items)
            positive_count = sum(1 for item in news_items if item['sentiment'] == 'positive')
            negative_count = sum(1 for item in news_items if item['sentiment'] == 'negative')
            
            overall_sentiment = 'positive' if avg_sentiment_score > 55 else ('negative' if avg_sentiment_score < 45 else 'neutral')
            
            result = {
                'ticker': ticker,
                'news_items': news_items,
                'overall_sentiment': overall_sentiment,
                'sentiment_score': round(avg_sentiment_score, 2),
                'positive_count': positive_count,
                'negative_count': negative_count,
                'neutral_count': len(news_items) - positive_count - negative_count,
                'total_news': len(news_items)
            }
            
            # Cache the results
            self.db.save_news(ticker, news_items)
            logger.info(f"Fetched {len(news_items)} news items for {ticker}, overall sentiment: {overall_sentiment}")
            
            return result
        else:
            logger.warning(f"No news found for {ticker}")
            return {
                'ticker': ticker,
                'news_items': [],
                'overall_sentiment': 'neutral',
                'sentiment_score': 50.0,
                'total_news': 0
            }

