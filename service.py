"""CLI service for Market Data Fetcher."""
import asyncio
import sys
import json
from typing import Optional
from orchestrator import Orchestrator
from utils.logger import setup_logger

logger = setup_logger("Service")


class CLIService:
    """Command-line interface service."""
    
    def __init__(self):
        self.orchestrator = Orchestrator()
        logger.info("CLI Service started")
    
    def format_price_output(self, data: dict, json_mode: bool = False) -> str:
        """Format price data for output."""
        price_data = data.get('data', {})
        
        if json_mode:
            return json.dumps(data, indent=2)
        
        if 'error' in price_data:
            return f"Error: {price_data['error']}"
        
        ticker = price_data.get('ticker', 'N/A')
        price = price_data.get('price', 0)
        change = price_data.get('change', 0)
        change_pct = price_data.get('change_percent', 0)
        
        change_str = f"+${change:.2f} (+{change_pct:.2f}%)" if change >= 0 else f"${change:.2f} ({change_pct:.2f}%)"
        
        output = f"""
╔═══════════════════════════════════════╗
║  LIVE PRICE: {ticker:<20} ║
╠═══════════════════════════════════════╣
║  Current Price: ${price:>10.2f}          ║
║  Change:        {change_str:>20} ║
║  Open:          ${price_data.get('open', 0):>10.2f}          ║
║  High:          ${price_data.get('high', 0):>10.2f}          ║
║  Low:           ${price_data.get('low', 0):>10.2f}          ║
║  Volume:        {price_data.get('volume', 0):>15,} ║
╚═══════════════════════════════════════╝
"""
        return output
    
    def format_news_output(self, data: dict, json_mode: bool = False) -> str:
        """Format news data for output."""
        news_data = data.get('data', {})
        
        if json_mode:
            return json.dumps(data, indent=2)
        
        if 'error' in news_data:
            return f"Error: {news_data['error']}"
        
        ticker = news_data.get('ticker', 'N/A')
        news_items = news_data.get('news_items', [])
        overall_sentiment = news_data.get('overall_sentiment', 'neutral')
        sentiment_score = news_data.get('sentiment_score', 50.0)
        
        output = f"""
╔═══════════════════════════════════════╗
║  NEWS: {ticker:<28} ║
╠═══════════════════════════════════════╣
║  Overall Sentiment: {overall_sentiment.upper():<10} ({sentiment_score:.1f}/100) ║
║  Total News Items: {len(news_items):<20} ║
╠═══════════════════════════════════════╣
"""
        
        for i, item in enumerate(news_items[:5], 1):
            title = item.get('title', 'No title')[:60]
            sentiment = item.get('sentiment', 'neutral')
            output += f"║  {i}. [{sentiment.upper():<8}] {title:<40} ║\n"
            if item.get('summary'):
                summary = item.get('summary', '')[:55]
                output += f"║     {summary:<55} ║\n"
        
        output += "╚═══════════════════════════════════════╝\n"
        return output
    
    def format_signal_output(self, data: dict, json_mode: bool = False) -> str:
        """Format signal data for output."""
        signal_data = data.get('data', {})
        
        if json_mode:
            return json.dumps(data, indent=2)
        
        if 'error' in signal_data:
            return f"Error: {signal_data['error']}"
        
        ticker = signal_data.get('ticker', 'N/A')
        signal = signal_data.get('signal', 'HOLD')
        confidence = signal_data.get('confidence', 0)
        reasons = signal_data.get('reasons', [])
        indicators = signal_data.get('indicators', {})
        
        # Signal emoji
        signal_emoji = "🟢" if signal == "BUY" else ("🔴" if signal == "SELL" else "🟡")
        
        output = f"""
╔═══════════════════════════════════════╗
║  TRADE SIGNAL: {ticker:<22} ║
╠═══════════════════════════════════════╣
║  Signal:    {signal_emoji} {signal:<5} ({confidence:.1f}% confidence) ║
║  Price:     ${signal_data.get('current_price', 0):>10.2f}          ║
╠═══════════════════════════════════════╣
║  Indicators:                          ║
║    RSI:     {indicators.get('rsi', 0):>6.2f}                        ║
║    MACD:    {indicators.get('macd', {}).get('macd', 0):>6.2f}                        ║
║    Signal:  {indicators.get('macd', {}).get('signal', 0):>6.2f}                        ║
╠═══════════════════════════════════════╣
║  Reasons:                              ║
"""
        
        for reason in reasons[:5]:
            output += f"║    • {reason:<50} ║\n"
        
        output += "╚═══════════════════════════════════════╝\n"
        return output
    
    def format_scan_output(self, data: dict, json_mode: bool = False) -> str:
        """Format scan results for output."""
        if json_mode:
            return json.dumps(data, indent=2)
        
        results = data.get('data', [])
        
        output = f"""
╔═══════════════════════════════════════════════════════════════╗
║  PROMISING STOCKS SCAN (Top {len(results)})                                    ║
╠═══════════════════════════════════════════════════════════════╣
║  {'Ticker':<10} {'Price':>10} {'Score':>6} {'RSI':>6} {'Signals':<30} ║
╠═══════════════════════════════════════════════════════════════╣
"""
        
        for result in results:
            ticker = result.get('ticker', 'N/A')
            price = result.get('current_price', 0)
            score = result.get('score', 0)
            rsi = result.get('rsi', 0)
            signals = '; '.join(result.get('signals', [])[:2])
            if len(signals) > 30:
                signals = signals[:27] + "..."
            
            output += f"║  {ticker:<10} ${price:>9.2f} {score:>5.0f} {rsi:>5.1f} {signals:<30} ║\n"
        
        output += "╚═══════════════════════════════════════════════════════════════╝\n"
        return output
    
    def format_all_output(self, data: dict, json_mode: bool = False) -> str:
        """Format comprehensive analysis output."""
        if json_mode:
            return json.dumps(data, indent=2)
        
        ticker = data.get('ticker', 'N/A')
        all_data = data.get('data', {})
        
        price_data = all_data.get('price', {})
        news_data = all_data.get('news', {})
        promising_data = all_data.get('promising_analysis', {})
        signal_data = all_data.get('signal', {})
        
        output = f"""
╔═══════════════════════════════════════════════════════════════╗
║  COMPREHENSIVE ANALYSIS: {ticker:<35} ║
╠═══════════════════════════════════════════════════════════════╣
"""
        
        # Price section
        if 'error' not in price_data and price_data.get('price'):
            price = price_data.get('price', 0)
            change = price_data.get('change', 0)
            change_pct = price_data.get('change_percent', 0)
            change_str = f"+${change:.2f} (+{change_pct:.2f}%)" if change >= 0 else f"${change:.2f} ({change_pct:.2f}%)"
            output += f"║  📊 Live Price: ${price:.2f} {change_str:<20} ║\n"
        
        # News section
        if 'error' not in news_data:
            sentiment = news_data.get('overall_sentiment', 'neutral')
            sentiment_score = news_data.get('sentiment_score', 50.0)
            news_count = news_data.get('total_news', 0)
            output += f"║  📰 News: {sentiment.upper()} sentiment ({sentiment_score:.1f}/100) - {news_count} articles ║\n"
        
        # Promising analysis
        if 'error' not in promising_data:
            score = promising_data.get('score', 0)
            rsi = promising_data.get('rsi', 0)
            rsi_status = "oversold" if rsi < 30 else ("overbought" if rsi > 70 else "neutral")
            output += f"║  ⭐ Promising Score: {score:.0f}/100 | RSI: {rsi:.1f} ({rsi_status}) ║\n"
        
        # Signal
        if 'error' not in signal_data:
            signal = signal_data.get('signal', 'HOLD')
            confidence = signal_data.get('confidence', 0)
            signal_emoji = "🟢" if signal == "BUY" else ("🔴" if signal == "SELL" else "🟡")
            output += f"║  {signal_emoji} SIGNAL: {signal} ({confidence:.1f}% confidence) ║\n"
        
        output += "╚═══════════════════════════════════════════════════════════════╝\n"
        return output
    
    async def process_command(self, command: str, json_mode: bool = False) -> str:
        """Process a command and return formatted output."""
        parts = command.strip().split()
        if not parts:
            return "Invalid command. Use /help for available commands."
        
        cmd = parts[0].lower()
        
        try:
            if cmd == "/price" and len(parts) > 1:
                result = await self.orchestrator.get_price(parts[1])
                return self.format_price_output(result, json_mode)
            
            elif cmd == "/news" and len(parts) > 1:
                result = await self.orchestrator.get_news(parts[1])
                return self.format_news_output(result, json_mode)
            
            elif cmd == "/signal" and len(parts) > 1:
                result = await self.orchestrator.get_signal(parts[1])
                return self.format_signal_output(result, json_mode)
            
            elif cmd == "/scan":
                tickers = parts[1:] if len(parts) > 1 else None
                result = await self.orchestrator.scan_promising(tickers)
                return self.format_scan_output(result, json_mode)
            
            elif cmd == "/all" and len(parts) > 1:
                result = await self.orchestrator.get_all(parts[1])
                return self.format_all_output(result, json_mode)
            
            elif cmd == "/help":
                return """
╔═══════════════════════════════════════╗
║  MARKET DATA FETCHER - COMMANDS       ║
╠═══════════════════════════════════════╣
║  /price <ticker>    Get live price    ║
║  /news <ticker>     Get latest news   ║
║  /signal <ticker>   Get trade signal  ║
║  /scan [tickers]    Scan promising    ║
║  /all <ticker>      Full analysis     ║
║  /help              Show this help    ║
║  /exit              Exit application  ║
╚═══════════════════════════════════════╝
"""
            
            elif cmd == "/exit":
                return "exit"
            
            else:
                return f"Unknown command: {cmd}. Use /help for available commands."
        
        except Exception as e:
            logger.error(f"Error processing command: {str(e)}")
            return f"Error: {str(e)}"
    
    async def run_interactive(self):
        """Run interactive CLI mode."""
        print("""
╔═══════════════════════════════════════╗
║  LIVE MARKET DATA FETCHER            ║
║  Type /help for commands              ║
╚═══════════════════════════════════════╝
""")
        
        while True:
            try:
                command = input("\n> ").strip()
                if not command:
                    continue
                
                output = await self.process_command(command)
                if output == "exit":
                    print("Goodbye!")
                    break
                
                print(output)
            
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except EOFError:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in interactive mode: {str(e)}")
                print(f"Error: {str(e)}")


async def main():
    """Main entry point."""
    service = CLIService()
    
    # Check if command line arguments provided
    if len(sys.argv) > 1:
        # Non-interactive mode
        command = " ".join(sys.argv[1:])
        json_mode = "--json" in sys.argv
        if json_mode:
            command = command.replace("--json", "").strip()
        
        output = await service.process_command(command, json_mode)
        print(output)
    else:
        # Interactive mode
        await service.run_interactive()


if __name__ == "__main__":
    asyncio.run(main())

