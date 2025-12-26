# Quick Start Guide

## Installation (3 steps)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Optional: Set up API keys** (create `.env` file):
   ```
   FINNHUB_API_KEY=your_key
   NEWSAPI_KEY=your_key
   ```

3. **Run the application:**
   ```bash
   # CLI mode
   python service.py
   
   # Or Streamlit dashboard
   streamlit run dashboard.py
   ```

## Quick Examples

### CLI Commands
```bash
# Get price
python service.py /price AAPL

# Get news
python service.py /news TSLA

# Get trade signal
python service.py /signal MSFT

# Scan for promising stocks
python service.py /scan

# Full analysis
python service.py /all AAPL
```

### Interactive Mode
```bash
python service.py
> /price AAPL
> /all TSLA
> /scan
> /exit
```

## First Run

On first run, the system will:
- Create SQLite database (`market_data.db`)
- Initialize all agents
- Start fetching data

**Note:** Some API calls may take a few seconds on first run. Subsequent calls use cache for faster responses.

## Troubleshooting

- **Import errors**: Make sure all dependencies are installed: `pip install -r requirements.txt`
- **API rate limits**: Wait a few minutes between requests or add API keys
- **No data**: Check your internet connection and ticker symbol validity

