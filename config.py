"""Configuration module for Market Data Fetcher."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Keys
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")

# Database
DB_PATH = os.getenv("DB_PATH", "market_data.db")

# Update frequencies (seconds)
PRICE_UPDATE_FREQUENCY = int(os.getenv("PRICE_UPDATE_FREQUENCY", "60"))
NEWS_UPDATE_FREQUENCY = int(os.getenv("NEWS_UPDATE_FREQUENCY", "300"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")

# Default stock list for scanning
DEFAULT_STOCK_LIST = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "JPM", "V", "JNJ",
    "WMT", "PG", "MA", "UNH", "HD", "DIS", "BAC", "ADBE", "PYPL", "NFLX"
]



