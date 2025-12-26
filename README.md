# Live Market Data Fetcher

A Python-based modular agent system for fetching real-time stock market data, analyzing news sentiment, identifying promising stocks, and generating trade signals.

## Features

- 📊 **Live Price Data** - Real-time stock prices with volume and daily movements
- 📰 **News Analysis** - Latest news headlines with sentiment analysis
- 🔍 **Stock Scanner** - Identify promising stocks based on technical indicators
- 📈 **Trade Signals** - BUY/SELL/HOLD recommendations with confidence scores
- 💾 **SQLite Caching** - Reduce API calls with local database caching
- 🎨 **Streamlit Dashboard** - Beautiful web UI for data visualization
- ⚡ **Async Operations** - Fast parallel data fetching

## Architecture

The system uses a modular agent-based architecture:

- **PriceAgent** - Fetches live market prices using yfinance
- **NewsAgent** - Fetches and analyzes news sentiment (Finnhub, NewsAPI, Yahoo Finance)
- **PromisingStockAgent** - Identifies promising stocks using RSI, MA, volume analysis
- **TradeSignalAgent** - Generates trade signals using MACD, RSI, EMA crossover
- **Orchestrator** - Coordinates all agents and provides unified interface

## Installation

1. **Clone or download this repository**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables (optional):**
   - Copy `.env.example` to `.env` (if available)
   - Add your API keys:
     ```
     FINNHUB_API_KEY=your_key_here
     NEWSAPI_KEY=your_key_here
     ALPHA_VANTAGE_API_KEY=your_key_here
     ```
   
   **Note:** The system works without API keys using Yahoo Finance as fallback, but API keys provide better news coverage.

## Usage

### CLI Mode (Interactive)

Run the interactive command-line interface:

```bash
python service.py
```

Available commands:
- `/price <ticker>` - Get live price for a ticker
- `/news <ticker>` - Get latest news and sentiment
- `/signal <ticker>` - Get trade signal (BUY/SELL/HOLD)
- `/scan [tickers]` - Scan for promising stocks (uses default list if no tickers provided)
- `/all <ticker>` - Get comprehensive analysis (price, news, signal, promising score)
- `/help` - Show help message
- `/exit` - Exit application

**Examples:**
```
> /price AAPL
> /news TSLA
> /signal MSFT
> /scan AAPL MSFT GOOGL
> /all HDFCBANK.NS
```

### CLI Mode (Non-Interactive)

Run commands directly from command line:

```bash
# Get price
python service.py /price AAPL

# Get news
python service.py /news TSLA

# Get signal
python service.py /signal MSFT

# Scan stocks
python service.py /scan

# Full analysis
python service.py /all AAPL

# JSON output
python service.py /price AAPL --json
```

### Streamlit Dashboard

Launch the web-based dashboard:

```bash
streamlit run dashboard.py
```

The dashboard provides:
- **Price Lookup** - Real-time price data
- **News Analysis** - News sentiment analysis
- **Trade Signals** - Technical analysis and signals
- **Stock Scanner** - Promising stocks finder
- **Full Analysis** - Comprehensive ticker analysis

## How It Works

### PriceAgent
- Fetches live prices from Yahoo Finance (yfinance)
- Caches data in SQLite database
- Returns: price, open, close, high, low, volume, change, change_percent

### NewsAgent
- Fetches news from multiple sources (Finnhub, NewsAPI, Yahoo Finance)
- Analyzes sentiment using TextBlob
- Returns: news items with sentiment scores (positive/neutral/negative)

### PromisingStockAgent
- Analyzes stocks based on:
  - **RSI** - Oversold (<30) or Overbought (>70)
  - **50-day Moving Average** - Price above/below MA
  - **Volume Breakout** - Volume significantly above average
  - **Price Momentum** - Recent price movements
- Returns: Top N candidates with scores and justifications

### TradeSignalAgent
- Uses technical indicators:
  - **MACD** - Moving Average Convergence Divergence
  - **RSI** - Relative Strength Index
  - **EMA Crossover** - 12-day and 26-day EMA
- Generates BUY/SELL/HOLD signals with confidence scores (0-100%)

## Database

The system uses SQLite for caching:
- **prices** - Cached price data
- **historical_data** - Historical price records
- **news_cache** - Cached news articles

Database file: `market_data.db` (configurable via `.env`)

## Configuration

Edit `config.py` or use environment variables:

- `PRICE_UPDATE_FREQUENCY` - Price update frequency in seconds (default: 60)
- `NEWS_UPDATE_FREQUENCY` - News update frequency in seconds (default: 300)
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)
- `DEFAULT_STOCK_LIST` - Default stocks for scanning

## Logging

The system uses Python's logging module with DEBUG level by default. Logs include:
- Agent actions and status
- API calls and responses
- Errors and warnings
- Cache hits/misses

## Examples

### Example 1: Get Price
```
> /price AAPL

╔═══════════════════════════════════════╗
║  LIVE PRICE: AAPL                     ║
╠═══════════════════════════════════════╣
║  Current Price: $   175.43           ║
║  Change:        +$2.15 (+1.24%)      ║
║  Open:          $   173.50           ║
║  High:          $   176.20           ║
║  Low:           $   173.10           ║
║  Volume:             45,234,567       ║
╚═══════════════════════════════════════╝
```

### Example 2: Full Analysis
```
> /all TSLA

╔═══════════════════════════════════════════════════════════════╗
║  COMPREHENSIVE ANALYSIS: TSLA                                 ║
╠═══════════════════════════════════════════════════════════════╣
║  📊 Live Price: $245.50 +$5.20 (+2.16%)                      ║
║  📰 News: POSITIVE sentiment (62.3/100) - 8 articles          ║
║  ⭐ Promising Score: 75/100 | RSI: 28.5 (oversold)            ║
║  🟢 SIGNAL: BUY (82.5% confidence)                            ║
╚═══════════════════════════════════════════════════════════════╝
```

## Requirements

- Python 3.8+
- See `requirements.txt` for all dependencies

## API Keys (Optional)

While the system works without API keys, you can get better news coverage with:

1. **Finnhub** - https://finnhub.io/ (Free tier available)
2. **NewsAPI** - https://newsapi.org/ (Free tier available)
3. **Alpha Vantage** - https://www.alphavantage.co/ (Free tier available)

## Troubleshooting

### "No module named 'yfinance'"
```bash
pip install -r requirements.txt
```

### "Rate limit exceeded"
- The system includes caching to reduce API calls
- Wait a few minutes and try again
- Consider adding API keys for better rate limits

### "Insufficient historical data"
- Some tickers may not have enough historical data
- Try a different ticker or wait for more data to accumulate

## License

This project is provided as-is for educational and personal use.

## Disclaimer

This tool is for informational purposes only. It does not provide financial advice. Always do your own research and consult with a financial advisor before making investment decisions.

