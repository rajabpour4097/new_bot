"""
Signal Generator Module
Generates entry signals based on M5 confirmation
"""

import pandas as pd


class SignalGenerator:
    """Generates entry signals on M5 timeframe"""
    
    def __init__(self, confirmation_type='rejection', rejection_body_ratio=0.6,
                 consolidation_bars=3):
        """
        Initialize SignalGenerator
        
        Args:
            confirmation_type: 'rejection' or 'consolidation'
            rejection_body_ratio: Minimum body ratio for rejection candle
            consolidation_bars: Number of bars for consolidation pattern
        """
        self.confirmation_type = confirmation_type
        self.rejection_body_ratio = rejection_body_ratio
        self.consolidation_bars = consolidation_bars
        
    def is_bullish_rejection(self, candle):
        """
        Check if candle is a bullish rejection candle
        
        Args:
            candle: Series with OHLC data
            
        Returns:
            bool: True if bullish rejection detected
        """
        body = abs(candle['close'] - candle['open'])
        total_range = candle['high'] - candle['low']
        
        if total_range == 0:
            return False
        
        body_ratio = body / total_range
        
        # Bullish candle (close > open)
        is_bullish = candle['close'] > candle['open']
        
        # Body is significant part of candle
        has_body = body_ratio >= self.rejection_body_ratio
        
        # Lower wick is small (rejection from below)
        lower_wick = candle['open'] - candle['low']
        upper_wick = candle['high'] - candle['close']
        
        # Rejection candle should have small lower wick
        rejected_low = lower_wick < (total_range * 0.3)
        
        return is_bullish and has_body and rejected_low
    
    def is_bearish_rejection(self, candle):
        """
        Check if candle is a bearish rejection candle
        
        Args:
            candle: Series with OHLC data
            
        Returns:
            bool: True if bearish rejection detected
        """
        body = abs(candle['close'] - candle['open'])
        total_range = candle['high'] - candle['low']
        
        if total_range == 0:
            return False
        
        body_ratio = body / total_range
        
        # Bearish candle (close < open)
        is_bearish = candle['close'] < candle['open']
        
        # Body is significant part of candle
        has_body = body_ratio >= self.rejection_body_ratio
        
        # Upper wick is small (rejection from above)
        upper_wick = candle['high'] - candle['open']
        lower_wick = candle['close'] - candle['low']
        
        # Rejection candle should have small upper wick
        rejected_high = upper_wick < (total_range * 0.3)
        
        return is_bearish and has_body and rejected_high
    
    def detect_consolidation_break(self, m5_data, direction):
        """
        Detect consolidation pattern and break
        
        Args:
            m5_data: DataFrame with M5 data
            direction: 'BUY' or 'SELL'
            
        Returns:
            bool: True if consolidation break detected
        """
        if len(m5_data) < self.consolidation_bars + 1:
            return False
        
        # Get consolidation candles
        consol_candles = m5_data.iloc[-(self.consolidation_bars+1):-1]
        latest = m5_data.iloc[-1]
        
        # Calculate consolidation range
        consol_high = consol_candles['high'].max()
        consol_low = consol_candles['low'].min()
        consol_range = consol_high - consol_low
        
        # Check if consolidation is tight
        avg_body = abs(consol_candles['close'] - consol_candles['open']).mean()
        
        if consol_range < avg_body * 2:  # Tight consolidation
            if direction == 'BUY':
                # Check if latest candle breaks above consolidation
                if latest['close'] > consol_high:
                    return True
            elif direction == 'SELL':
                # Check if latest candle breaks below consolidation
                if latest['close'] < consol_low:
                    return True
        
        return False
    
    def generate_signal(self, m5_data, pullback_info):
        """
        Generate entry signal based on M5 confirmation
        
        Args:
            m5_data: DataFrame with M5 candlestick data
            pullback_info: Pullback validation info
            
        Returns:
            dict: Signal info or None
        """
        if pullback_info is None or not pullback_info.get('valid'):
            return None
        
        if len(m5_data) == 0:
            return None
        
        latest_candle = m5_data.iloc[-1]
        direction = pullback_info['direction']
        
        signal_triggered = False
        signal_reason = ""
        
        if self.confirmation_type == 'rejection':
            if direction == 'BUY':
                if self.is_bullish_rejection(latest_candle):
                    signal_triggered = True
                    signal_reason = "Bullish rejection candle on M5"
            
            elif direction == 'SELL':
                if self.is_bearish_rejection(latest_candle):
                    signal_triggered = True
                    signal_reason = "Bearish rejection candle on M5"
        
        elif self.confirmation_type == 'consolidation':
            if self.detect_consolidation_break(m5_data, direction):
                signal_triggered = True
                signal_reason = f"Consolidation break in {direction} direction"
        
        if signal_triggered:
            return {
                'valid': True,
                'direction': direction,
                'signal_candle': latest_candle,
                'signal_time': latest_candle['time'],
                'signal_price': latest_candle['close'],
                'reason': signal_reason,
                'pullback_info': pullback_info
            }
        
        return None
    
    def calculate_entry_price(self, signal_info, tick_data):
        """
        Calculate actual entry price based on signal
        
        Args:
            signal_info: Signal information
            tick_data: Current tick data
            
        Returns:
            float: Entry price
        """
        if signal_info['direction'] == 'BUY':
            return tick_data['ask']
        elif signal_info['direction'] == 'SELL':
            return tick_data['bid']
        
        return None
