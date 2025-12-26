"""PromisingStockAgent - Identifies promising stocks based on technical indicators."""
import pandas as pd
import numpy as np
from typing import List, Dict, Any
import logging
from agents.price_agent import PriceAgent
from utils.logger import setup_logger
import asyncio

logger = setup_logger("PromisingStockAgent")


class PromisingStockAgent:
    """Agent for identifying promising stocks."""
    
    def __init__(self):
        self.price_agent = PriceAgent()
        logger.debug("PromisingStockAgent initialized")
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate Relative Strength Index."""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1] if not rsi.empty else 50.0
    
    def calculate_ma(self, prices: pd.Series, period: int = 50) -> float:
        """Calculate Moving Average."""
        return prices.rolling(window=period).mean().iloc[-1] if len(prices) >= period else None
    
    def calculate_volume_breakout(self, current_volume: int, avg_volume: float, threshold: float = 1.5) -> bool:
        """Check if volume is significantly above average."""
        if avg_volume == 0:
            return False
        return current_volume >= (avg_volume * threshold)
    
    async def analyze_stock(self, ticker: str) -> Dict[str, Any]:
        """
        Analyze a single stock for promising signals.
        
        Returns:
            Dictionary with analysis results
        """
        logger.debug(f"Analyzing {ticker} for promising signals")
        
        try:
            # Fetch current price
            price_data = await self.price_agent.fetch_price(ticker, use_cache=False)
            if 'error' in price_data or price_data.get('price') is None:
                return {
                    'ticker': ticker,
                    'score': 0,
                    'signals': [],
                    'error': price_data.get('error', 'Failed to fetch price')
                }
            
            # Fetch historical data
            historical = self.price_agent.get_historical_data(ticker, period="3mo")
            if len(historical) < 50:
                return {
                    'ticker': ticker,
                    'score': 0,
                    'signals': [],
                    'error': 'Insufficient historical data'
                }
            
            # Convert to DataFrame
            df = pd.DataFrame(historical)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Calculate indicators
            closes = pd.Series(df['close'].values)
            volumes = pd.Series(df['volume'].values)
            
            rsi = self.calculate_rsi(closes)
            ma_50 = self.calculate_ma(closes, period=50)
            current_price = price_data['price']
            current_volume = price_data['volume']
            avg_volume = volumes.tail(20).mean()
            
            # Analyze signals
            signals = []
            score = 0
            
            # RSI signals
            if rsi < 30:
                signals.append(f"RSI {rsi:.1f} - Oversold (potential buy)")
                score += 30
            elif rsi > 70:
                signals.append(f"RSI {rsi:.1f} - Overbought (potential sell)")
                score += 20
            
            # Moving average signal
            if ma_50 and current_price > ma_50:
                signals.append(f"Price ${current_price:.2f} above 50-day MA ${ma_50:.2f}")
                score += 25
            elif ma_50 and current_price < ma_50:
                signals.append(f"Price ${current_price:.2f} below 50-day MA ${ma_50:.2f}")
                score += 10
            
            # Volume breakout
            if self.calculate_volume_breakout(current_volume, avg_volume):
                signals.append(f"Volume breakout: {current_volume:,} vs avg {avg_volume:,.0f}")
                score += 25
            
            # Price momentum
            if len(closes) >= 5:
                recent_change = (closes.iloc[-1] - closes.iloc[-5]) / closes.iloc[-5] * 100
                if recent_change > 5:
                    signals.append(f"Strong momentum: +{recent_change:.1f}% in 5 days")
                    score += 20
                elif recent_change < -5:
                    signals.append(f"Negative momentum: {recent_change:.1f}% in 5 days")
                    score -= 10
            
            result = {
                'ticker': ticker,
                'current_price': current_price,
                'rsi': round(rsi, 2),
                'ma_50': round(ma_50, 2) if ma_50 else None,
                'volume_ratio': round(current_volume / avg_volume, 2) if avg_volume > 0 else 0,
                'score': min(100, max(0, score)),  # Clamp between 0-100
                'signals': signals,
                'justification': '; '.join(signals) if signals else 'No strong signals'
            }
            
            logger.info(f"Analyzed {ticker}: score={result['score']}, signals={len(signals)}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing {ticker}: {str(e)}")
            return {
                'ticker': ticker,
                'score': 0,
                'signals': [],
                'error': str(e)
            }
    
    async def scan_stocks(self, tickers: List[str], top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Scan multiple stocks and return top N promising candidates.
        
        Args:
            tickers: List of ticker symbols
            top_n: Number of top candidates to return
            
        Returns:
            List of analysis results sorted by score
        """
        logger.info(f"Scanning {len(tickers)} stocks for promising candidates")
        
        # Analyze all stocks
        tasks = [self.analyze_stock(ticker) for ticker in tickers]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out errors and sort by score
        valid_results = [
            r for r in results 
            if isinstance(r, dict) and 'error' not in r and r.get('score', 0) > 0
        ]
        
        # Sort by score descending
        valid_results.sort(key=lambda x: x.get('score', 0), reverse=True)
        
        top_candidates = valid_results[:top_n]
        logger.info(f"Found {len(top_candidates)} promising candidates")
        
        return top_candidates



