"""Orchestrator - Coordinates all agents and provides unified interface."""
import asyncio
from typing import Dict, Any, List, Optional
import logging
from agents.price_agent import PriceAgent
from agents.promising_stock_agent import PromisingStockAgent
from agents.news_agent import NewsAgent
from agents.trade_signal_agent import TradeSignalAgent
from utils.database import Database
from utils.logger import setup_logger
from config import DEFAULT_STOCK_LIST

logger = setup_logger("Orchestrator")


class Orchestrator:
    """Main orchestrator for coordinating all agents."""
    
    def __init__(self):
        self.db = Database()
        self.price_agent = PriceAgent(self.db)
        self.promising_agent = PromisingStockAgent()
        self.news_agent = NewsAgent(self.db)
        self.signal_agent = TradeSignalAgent()
        logger.info("Orchestrator initialized")
    
    async def get_price(self, ticker: str) -> Dict[str, Any]:
        """Get price for a ticker."""
        logger.debug(f"Orchestrator: /price {ticker}")
        result = await self.price_agent.fetch_price(ticker)
        return {
            'command': 'price',
            'ticker': ticker,
            'data': result
        }
    
    async def get_news(self, ticker: str) -> Dict[str, Any]:
        """Get news for a ticker."""
        logger.debug(f"Orchestrator: /news {ticker}")
        result = await self.news_agent.fetch_news(ticker)
        return {
            'command': 'news',
            'ticker': ticker,
            'data': result
        }
    
    async def get_signal(self, ticker: str) -> Dict[str, Any]:
        """Get trade signal for a ticker."""
        logger.debug(f"Orchestrator: /signal {ticker}")
        result = self.signal_agent.generate_signal(ticker)
        return {
            'command': 'signal',
            'ticker': ticker,
            'data': result
        }
    
    async def scan_promising(self, tickers: Optional[List[str]] = None, top_n: int = 10) -> Dict[str, Any]:
        """Scan for promising stocks."""
        if tickers is None:
            tickers = DEFAULT_STOCK_LIST
        
        logger.debug(f"Orchestrator: /scan (scanning {len(tickers)} stocks)")
        results = await self.promising_agent.scan_stocks(tickers, top_n=top_n)
        return {
            'command': 'scan',
            'tickers_scanned': len(tickers),
            'top_n': top_n,
            'data': results
        }
    
    async def get_all(self, ticker: str) -> Dict[str, Any]:
        """Get comprehensive analysis for a ticker (price, news, promising score, signal)."""
        logger.debug(f"Orchestrator: /all {ticker}")
        
        # Fetch all data in parallel
        price_task = self.price_agent.fetch_price(ticker, use_cache=False)
        news_task = self.news_agent.fetch_news(ticker, use_cache=False)
        promising_task = self.promising_agent.analyze_stock(ticker)
        # Run signal generation in thread pool for async compatibility
        loop = asyncio.get_event_loop()
        signal_task = loop.run_in_executor(None, self.signal_agent.generate_signal, ticker)
        
        price, news, promising, signal = await asyncio.gather(
            price_task, news_task, promising_task, signal_task,
            return_exceptions=True
        )
        
        # Handle exceptions
        if isinstance(price, Exception):
            price = {'error': str(price)}
        if isinstance(news, Exception):
            news = {'error': str(news)}
        if isinstance(promising, Exception):
            promising = {'error': str(promising)}
        if isinstance(signal, Exception):
            signal = {'error': str(signal)}
        
        return {
            'command': 'all',
            'ticker': ticker,
            'data': {
                'price': price if isinstance(price, dict) else price,
                'news': news if isinstance(news, dict) else news,
                'promising_analysis': promising if isinstance(promising, dict) else promising,
                'signal': signal if isinstance(signal, dict) else signal
            }
        }

