"""Streamlit dashboard for Market Data Fetcher."""
import streamlit as st
import asyncio
from orchestrator import Orchestrator
from config import DEFAULT_STOCK_LIST

# Page config
st.set_page_config(
    page_title="Live Market Data Fetcher",
    page_icon="📈",
    layout="wide"
)

# Initialize orchestrator
@st.cache_resource
def get_orchestrator():
    return Orchestrator()

orchestrator = get_orchestrator()

# Title
st.title("📈 Live Market Data Fetcher")
st.markdown("---")

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.selectbox(
    "Choose a page",
    ["Price Lookup", "News Analysis", "Trade Signals", "Stock Scanner", "Full Analysis"]
)

# Helper function to run async functions
def run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

# Price Lookup Page
if page == "Price Lookup":
    st.header("💰 Live Price Lookup")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("Enter ticker symbol", value="AAPL", key="price_ticker")
    with col2:
        if st.button("Fetch Price", key="fetch_price"):
            with st.spinner("Fetching price data..."):
                result = run_async(orchestrator.get_price(ticker))
                price_data = result.get('data', {})
                
                if 'error' not in price_data:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Current Price", f"${price_data.get('price', 0):.2f}")
                    with col2:
                        change = price_data.get('change', 0)
                        change_pct = price_data.get('change_percent', 0)
                        st.metric("Change", f"${change:.2f}", f"{change_pct:.2f}%")
                    with col3:
                        st.metric("Volume", f"{price_data.get('volume', 0):,}")
                    
                    st.markdown("### Price Details")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.write(f"**Open:** ${price_data.get('open', 0):.2f}")
                        st.write(f"**High:** ${price_data.get('high', 0):.2f}")
                    with col2:
                        st.write(f"**Close:** ${price_data.get('close', 0):.2f}")
                        st.write(f"**Low:** ${price_data.get('low', 0):.2f}")
                else:
                    st.error(f"Error: {price_data.get('error')}")

# News Analysis Page
elif page == "News Analysis":
    st.header("📰 News Analysis")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("Enter ticker symbol", value="AAPL", key="news_ticker")
    with col2:
        if st.button("Fetch News", key="fetch_news"):
            with st.spinner("Fetching news..."):
                result = run_async(orchestrator.get_news(ticker))
                news_data = result.get('data', {})
                
                if 'error' not in news_data:
                    sentiment = news_data.get('overall_sentiment', 'neutral')
                    sentiment_score = news_data.get('sentiment_score', 50.0)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Overall Sentiment", sentiment.upper(), f"{sentiment_score:.1f}/100")
                    with col2:
                        st.metric("Positive", news_data.get('positive_count', 0))
                    with col3:
                        st.metric("Negative", news_data.get('negative_count', 0))
                    
                    st.markdown("### Latest News")
                    for item in news_data.get('news_items', [])[:10]:
                        with st.expander(f"[{item.get('sentiment', 'neutral').upper()}] {item.get('title', 'No title')}"):
                            st.write(f"**Source:** {item.get('source', 'Unknown')}")
                            st.write(f"**Summary:** {item.get('summary', 'No summary')}")
                            if item.get('url'):
                                st.markdown(f"[Read more]({item.get('url')})")
                else:
                    st.error(f"Error: {news_data.get('error')}")

# Trade Signals Page
elif page == "Trade Signals":
    st.header("📊 Trade Signals")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("Enter ticker symbol", value="AAPL", key="signal_ticker")
    with col2:
        if st.button("Generate Signal", key="generate_signal"):
            with st.spinner("Analyzing trade signals..."):
                result = run_async(orchestrator.get_signal(ticker))
                signal_data = result.get('data', {})
                
                if 'error' not in signal_data:
                    signal = signal_data.get('signal', 'HOLD')
                    confidence = signal_data.get('confidence', 0)
                    
                    # Signal display
                    if signal == "BUY":
                        st.success(f"🟢 {signal} Signal - {confidence:.1f}% Confidence")
                    elif signal == "SELL":
                        st.error(f"🔴 {signal} Signal - {confidence:.1f}% Confidence")
                    else:
                        st.warning(f"🟡 {signal} Signal - {confidence:.1f}% Confidence")
                    
                    st.metric("Current Price", f"${signal_data.get('current_price', 0):.2f}")
                    
                    # Indicators
                    st.markdown("### Technical Indicators")
                    indicators = signal_data.get('indicators', {})
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("RSI", f"{indicators.get('rsi', 0):.2f}")
                    with col2:
                        st.metric("MACD", f"{indicators.get('macd', {}).get('macd', 0):.2f}")
                    with col3:
                        st.metric("Signal Line", f"{indicators.get('macd', {}).get('signal', 0):.2f}")
                    
                    # Reasons
                    st.markdown("### Analysis Reasons")
                    for reason in signal_data.get('reasons', []):
                        st.write(f"• {reason}")
                else:
                    st.error(f"Error: {signal_data.get('error')}")

# Stock Scanner Page
elif page == "Stock Scanner":
    st.header("🔍 Promising Stocks Scanner")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        tickers_input = st.text_input(
            "Enter tickers (comma-separated) or leave empty for default list",
            value="",
            key="scan_tickers"
        )
    with col2:
        top_n = st.number_input("Top N", min_value=5, max_value=50, value=10, key="top_n")
    
    if st.button("Scan Stocks", key="scan_stocks"):
        with st.spinner("Scanning stocks..."):
            tickers = [t.strip() for t in tickers_input.split(",")] if tickers_input else None
            result = run_async(orchestrator.scan_promising(tickers, top_n=top_n))
            results = result.get('data', [])
            
            if results:
                st.markdown(f"### Top {len(results)} Promising Stocks")
                
                for i, stock in enumerate(results, 1):
                    with st.expander(f"{i}. {stock.get('ticker')} - Score: {stock.get('score', 0):.0f}/100"):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Price", f"${stock.get('current_price', 0):.2f}")
                        with col2:
                            st.metric("RSI", f"{stock.get('rsi', 0):.2f}")
                        with col3:
                            st.metric("50-day MA", f"${stock.get('ma_50', 0):.2f}" if stock.get('ma_50') else "N/A")
                        
                        st.markdown("**Signals:**")
                        for signal in stock.get('signals', []):
                            st.write(f"• {signal}")
            else:
                st.warning("No promising stocks found.")

# Full Analysis Page
elif page == "Full Analysis":
    st.header("🎯 Comprehensive Analysis")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        ticker = st.text_input("Enter ticker symbol", value="AAPL", key="all_ticker")
    with col2:
        if st.button("Run Analysis", key="run_analysis"):
            with st.spinner("Running comprehensive analysis..."):
                result = run_async(orchestrator.get_all(ticker))
                all_data = result.get('data', {})
                
                # Price
                price_data = all_data.get('price', {})
                if 'error' not in price_data:
                    st.markdown("### 💰 Price")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Current Price", f"${price_data.get('price', 0):.2f}")
                    with col2:
                        change = price_data.get('change', 0)
                        change_pct = price_data.get('change_percent', 0)
                        st.metric("Change", f"${change:.2f}", f"{change_pct:.2f}%")
                    with col3:
                        st.metric("Volume", f"{price_data.get('volume', 0):,}")
                
                # News
                news_data = all_data.get('news', {})
                if 'error' not in news_data:
                    st.markdown("### 📰 News Sentiment")
                    sentiment = news_data.get('overall_sentiment', 'neutral')
                    sentiment_score = news_data.get('sentiment_score', 50.0)
                    st.metric("Sentiment", sentiment.upper(), f"{sentiment_score:.1f}/100")
                
                # Promising Analysis
                promising_data = all_data.get('promising_analysis', {})
                if 'error' not in promising_data:
                    st.markdown("### ⭐ Promising Score")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Score", f"{promising_data.get('score', 0):.0f}/100")
                    with col2:
                        st.metric("RSI", f"{promising_data.get('rsi', 0):.2f}")
                
                # Signal
                signal_data = all_data.get('signal', {})
                if 'error' not in signal_data:
                    st.markdown("### 📊 Trade Signal")
                    signal = signal_data.get('signal', 'HOLD')
                    confidence = signal_data.get('confidence', 0)
                    
                    if signal == "BUY":
                        st.success(f"🟢 {signal} - {confidence:.1f}% Confidence")
                    elif signal == "SELL":
                        st.error(f"🔴 {signal} - {confidence:.1f}% Confidence")
                    else:
                        st.warning(f"🟡 {signal} - {confidence:.1f}% Confidence")
                    
                    st.markdown("**Reasons:**")
                    for reason in signal_data.get('reasons', []):
                        st.write(f"• {reason}")

# Footer
st.markdown("---")
st.markdown("**Live Market Data Fetcher** - Built with Python, yfinance, and Streamlit")

