"""SQLite database module for caching market data."""
import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database handler for caching market data."""
    
    def __init__(self, db_path: str = "market_data.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Prices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prices (
                ticker TEXT,
                timestamp TEXT,
                price REAL,
                open REAL,
                close REAL,
                high REAL,
                low REAL,
                volume INTEGER,
                PRIMARY KEY (ticker, timestamp)
            )
        """)
        
        # Historical data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historical_data (
                ticker TEXT,
                date TEXT,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                PRIMARY KEY (ticker, date)
            )
        """)
        
        # News cache table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS news_cache (
                ticker TEXT,
                timestamp TEXT,
                news_data TEXT,
                PRIMARY KEY (ticker, timestamp)
            )
        """)
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def save_price(self, ticker: str, price_data: Dict[str, Any]):
        """Save price data to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute("""
            INSERT OR REPLACE INTO prices 
            (ticker, timestamp, price, open, close, high, low, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticker,
            timestamp,
            price_data.get('price'),
            price_data.get('open'),
            price_data.get('close'),
            price_data.get('high'),
            price_data.get('low'),
            price_data.get('volume', 0)
        ))
        
        conn.commit()
        conn.close()
    
    def get_latest_price(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Get latest cached price data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT price, open, close, high, low, volume, timestamp
            FROM prices
            WHERE ticker = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (ticker,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'price': row[0],
                'open': row[1],
                'close': row[2],
                'high': row[3],
                'low': row[4],
                'volume': row[5],
                'timestamp': row[6]
            }
        return None
    
    def save_historical_data(self, ticker: str, historical_data: list):
        """Save historical price data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for record in historical_data:
            cursor.execute("""
                INSERT OR REPLACE INTO historical_data
                (ticker, date, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                ticker,
                record.get('date'),
                record.get('open'),
                record.get('high'),
                record.get('low'),
                record.get('close'),
                record.get('volume', 0)
            ))
        
        conn.commit()
        conn.close()
    
    def get_historical_data(self, ticker: str, days: int = 100) -> list:
        """Get cached historical data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT date, open, high, low, close, volume
            FROM historical_data
            WHERE ticker = ?
            ORDER BY date DESC
            LIMIT ?
        """, (ticker, days))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'date': row[0],
                'open': row[1],
                'high': row[2],
                'low': row[3],
                'close': row[4],
                'volume': row[5]
            }
            for row in rows
        ]
    
    def save_news(self, ticker: str, news_data: list):
        """Cache news data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        timestamp = datetime.now().isoformat()
        cursor.execute("""
            INSERT OR REPLACE INTO news_cache
            (ticker, timestamp, news_data)
            VALUES (?, ?, ?)
        """, (ticker, timestamp, json.dumps(news_data)))
        
        conn.commit()
        conn.close()
    
    def get_cached_news(self, ticker: str) -> Optional[list]:
        """Get cached news data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT news_data, timestamp
            FROM news_cache
            WHERE ticker = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (ticker,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row[0])
        return None



