"""PriceAgent - Fetches live market prices."""
import yfinance as yf
import asyncio
from typing import Dict, List, Any, Optional
import logging
from utils.database import Database
from utils.logger import setup_logger

logger = setup_logger("PriceAgent")


class PriceAgent:
    """Agent for fetching live market prices."""
    
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
        logger.debug("PriceAgent initialized")
    
    async def fetch_price(self, ticker: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Fetch live market price for a ticker.
        
        Args:
            ticker: Stock ticker symbol
            use_cache: Whether to check cache first
            
        Returns:
            Dictionary with price data
        """
        ticker = ticker.upper()
        logger.debug(f"Fetching price for {ticker}")
        
        # Check cache first
        if use_cache:
            cached = self.db.get_latest_price(ticker)
            if cached:
                logger.debug(f"Using cached price for {ticker}")
                return cached
        
        try:
            # Fetch from yfinance
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Get current price data
            hist = stock.history(period="1d", interval="1m")
            
            if hist.empty:
                # Fallback to info data
                current_price = info.get('currentPrice') or info.get('regularMarketPrice', 0)
                open_price = info.get('open', 0)
                day_high = info.get('dayHigh', 0)
                day_low = info.get('dayLow', 0)
                volume = info.get('volume', 0)
            else:
                latest = hist.iloc[-1]
                current_price = float(latest['Close'])
                open_price = float(hist.iloc[0]['Open'])
                day_high = float(hist['High'].max())
                day_low = float(hist['Low'].min())
                volume = int(hist['Volume'].sum())
            
            # Get previous close
            prev_close = info.get('previousClose', current_price)
            
            price_data = {
                'ticker': ticker,
                'price': round(current_price, 2),
                'open': round(open_price, 2),
                'close': round(prev_close, 2),
                'high': round(day_high, 2),
                'low': round(day_low, 2),
                'volume': volume,
                'change': round(current_price - prev_close, 2),
                'change_percent': round(((current_price - prev_close) / prev_close * 100), 2) if prev_close > 0 else 0
            }
            
            # Cache the data
            self.db.save_price(ticker, price_data)
            logger.info(f"Fetched price for {ticker}: ${current_price}")
            
            return price_data
            
        except Exception as e:
            logger.error(f"Error fetching price for {ticker}: {str(e)}")
            return {
                'ticker': ticker,
                'error': str(e),
                'price': None
            }
    
    async def fetch_multiple_prices(self, tickers: List[str]) -> Dict[str, Dict[str, Any]]:
        """Fetch prices for multiple tickers asynchronously."""
        logger.debug(f"Fetching prices for {len(tickers)} tickers")
        tasks = [self.fetch_price(ticker) for ticker in tickers]
        results = await asyncio.gather(*tasks)
        
        return {result['ticker']: result for result in results if 'ticker' in result}
    
    def get_historical_data(self, ticker: str, period: str = "3mo") -> List[Dict[str, Any]]:
        """
        Fetch historical price data.
        
        Args:
            ticker: Stock ticker symbol
            period: Period to fetch (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            List of historical price records
        """
        ticker = ticker.upper()
        logger.debug(f"Fetching historical data for {ticker}, period: {period}")
        
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            
            if hist.empty:
                logger.warning(f"No historical data found for {ticker}")
                return []
            
            historical_data = []
            for date, row in hist.iterrows():
                historical_data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'open': float(row['Open']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'close': float(row['Close']),
                    'volume': int(row['Volume'])
                })
            
            # Cache historical data
            self.db.save_historical_data(ticker, historical_data)
            logger.info(f"Fetched {len(historical_data)} historical records for {ticker}")
            
            return historical_data
            
        except Exception as e:
            logger.error(f"Error fetching historical data for {ticker}: {str(e)}")
            return []



