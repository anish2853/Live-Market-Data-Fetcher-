"""TradeSignalAgent - Generates BUY/SELL/HOLD signals based on technical analysis."""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import logging
from agents.price_agent import PriceAgent
from utils.logger import setup_logger
import ta

logger = setup_logger("TradeSignalAgent")


class TradeSignalAgent:
    """Agent for generating trade signals based on technical indicators."""
    
    def __init__(self):
        self.price_agent = PriceAgent()
        logger.debug("TradeSignalAgent initialized")
    
    def calculate_macd(self, df: pd.DataFrame) -> Dict[str, float]:
        """Calculate MACD indicator."""
        try:
            macd = ta.trend.MACD(close=df['close'])
            macd_line = macd.macd().iloc[-1]
            signal_line = macd.macd_signal().iloc[-1]
            histogram = macd.macd_diff().iloc[-1]
            
            return {
                'macd': float(macd_line) if not pd.isna(macd_line) else 0.0,
                'signal': float(signal_line) if not pd.isna(signal_line) else 0.0,
                'histogram': float(histogram) if not pd.isna(histogram) else 0.0
            }
        except Exception as e:
            logger.error(f"Error calculating MACD: {str(e)}")
            return {'macd': 0.0, 'signal': 0.0, 'histogram': 0.0}
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate RSI indicator."""
        try:
            rsi = ta.momentum.RSIIndicator(close=df['close'], window=period)
            rsi_value = rsi.rsi().iloc[-1]
            return float(rsi_value) if not pd.isna(rsi_value) else 50.0
        except Exception as e:
            logger.error(f"Error calculating RSI: {str(e)}")
            return 50.0
    
    def calculate_ema_crossover(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate EMA crossover signals."""
        try:
            ema_12 = ta.trend.EMAIndicator(close=df['close'], window=12)
            ema_26 = ta.trend.EMAIndicator(close=df['close'], window=26)
            
            ema_12_value = ema_12.ema_indicator().iloc[-1]
            ema_26_value = ema_26.ema_indicator().iloc[-1]
            ema_12_prev = ema_12.ema_indicator().iloc[-2] if len(df) > 1 else ema_12_value
            ema_26_prev = ema_26.ema_indicator().iloc[-2] if len(df) > 1 else ema_26_value
            
            # Bullish crossover: EMA12 crosses above EMA26
            bullish_crossover = ema_12_prev <= ema_26_prev and ema_12_value > ema_26_value
            # Bearish crossover: EMA12 crosses below EMA26
            bearish_crossover = ema_12_prev >= ema_26_prev and ema_12_value < ema_26_value
            
            return {
                'ema_12': float(ema_12_value) if not pd.isna(ema_12_value) else 0.0,
                'ema_26': float(ema_26_value) if not pd.isna(ema_26_value) else 0.0,
                'bullish_crossover': bullish_crossover,
                'bearish_crossover': bearish_crossover,
                'above_ema': ema_12_value > ema_26_value
            }
        except Exception as e:
            logger.error(f"Error calculating EMA crossover: {str(e)}")
            return {
                'ema_12': 0.0,
                'ema_26': 0.0,
                'bullish_crossover': False,
                'bearish_crossover': False,
                'above_ema': False
            }
    
    def generate_signal(self, ticker: str) -> Dict[str, Any]:
        """
        Generate BUY/SELL/HOLD signal for a ticker.
        
        Returns:
            Dictionary with signal, confidence, and indicators
        """
        logger.debug(f"Generating trade signal for {ticker}")
        
        try:
            # Fetch historical data
            historical = self.price_agent.get_historical_data(ticker, period="6mo")
            if len(historical) < 50:
                return {
                    'ticker': ticker,
                    'signal': 'HOLD',
                    'confidence': 0,
                    'error': 'Insufficient historical data'
                }
            
            # Convert to DataFrame
            df = pd.DataFrame(historical)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values('date')
            
            # Calculate indicators
            macd = self.calculate_macd(df)
            rsi = self.calculate_rsi(df)
            ema = self.calculate_ema_crossover(df)
            
            # Get current price
            current_price = df['close'].iloc[-1]
            
            # Signal logic
            buy_signals = 0
            sell_signals = 0
            reasons = []
            
            # MACD signals
            if macd['histogram'] > 0 and macd['macd'] > macd['signal']:
                buy_signals += 1
                reasons.append("MACD bullish (MACD > Signal)")
            elif macd['histogram'] < 0 and macd['macd'] < macd['signal']:
                sell_signals += 1
                reasons.append("MACD bearish (MACD < Signal)")
            
            # RSI signals
            if rsi < 30:
                buy_signals += 2  # Strong oversold signal
                reasons.append(f"RSI oversold ({rsi:.1f})")
            elif rsi > 70:
                sell_signals += 2  # Strong overbought signal
                reasons.append(f"RSI overbought ({rsi:.1f})")
            elif rsi < 40:
                buy_signals += 1
                reasons.append(f"RSI below neutral ({rsi:.1f})")
            elif rsi > 60:
                sell_signals += 1
                reasons.append(f"RSI above neutral ({rsi:.1f})")
            
            # EMA crossover signals
            if ema['bullish_crossover']:
                buy_signals += 2
                reasons.append("EMA12 crossed above EMA26 (bullish)")
            elif ema['bearish_crossover']:
                sell_signals += 2
                reasons.append("EMA12 crossed below EMA26 (bearish)")
            elif ema['above_ema']:
                buy_signals += 1
                reasons.append("Price above EMA trend")
            else:
                sell_signals += 1
                reasons.append("Price below EMA trend")
            
            # Price momentum
            if len(df) >= 5:
                price_change = (df['close'].iloc[-1] - df['close'].iloc[-5]) / df['close'].iloc[-5] * 100
                if price_change > 3:
                    buy_signals += 1
                    reasons.append(f"Strong upward momentum (+{price_change:.1f}%)")
                elif price_change < -3:
                    sell_signals += 1
                    reasons.append(f"Strong downward momentum ({price_change:.1f}%)")
            
            # Determine signal
            signal_diff = buy_signals - sell_signals
            
            if signal_diff >= 3:
                signal = 'BUY'
                confidence = min(95, 60 + (signal_diff * 5))
            elif signal_diff <= -3:
                signal = 'SELL'
                confidence = min(95, 60 + (abs(signal_diff) * 5))
            else:
                signal = 'HOLD'
                confidence = max(30, 50 - abs(signal_diff) * 5)
            
            result = {
                'ticker': ticker,
                'signal': signal,
                'confidence': round(confidence, 1),
                'current_price': round(current_price, 2),
                'indicators': {
                    'macd': macd,
                    'rsi': round(rsi, 2),
                    'ema': ema
                },
                'reasons': reasons,
                'buy_signals': buy_signals,
                'sell_signals': sell_signals
            }
            
            logger.info(f"Generated {signal} signal for {ticker} with {confidence:.1f}% confidence")
            return result
            
        except Exception as e:
            logger.error(f"Error generating signal for {ticker}: {str(e)}")
            return {
                'ticker': ticker,
                'signal': 'HOLD',
                'confidence': 0,
                'error': str(e)
            }

