"""
Structure Detector Module
Detects structure breaks on M15 timeframe
"""

import pandas as pd
import numpy as np


class StructureDetector:
    """Detects structure and breakouts on M15"""
    
    def __init__(self, breakout_buffer_pips=2.0, swing_period=20, 
                 min_structure_age=5, pip_size=0.0001):
        """
        Initialize StructureDetector
        
        Args:
            breakout_buffer_pips: Minimum pips beyond structure for valid breakout
            swing_period: Period for detecting swing highs/lows
            min_structure_age: Minimum age of structure point (bars)
            pip_size: Size of one pip for the symbol
        """
        self.breakout_buffer_pips = breakout_buffer_pips
        self.swing_period = swing_period
        self.min_structure_age = min_structure_age
        self.pip_size = pip_size
        
    def find_swing_high(self, data, lookback=None):
        """
        Find most recent valid swing high
        
        Args:
            data: DataFrame with OHLC data
            lookback: Number of bars to look back
            
        Returns:
            dict: Swing high info or None
        """
        if lookback is None:
            lookback = len(data)
        
        recent_data = data.tail(lookback).reset_index(drop=True)
        period = self.swing_period
        
        swings = []
        highs = recent_data['high'].values
        
        for i in range(period, len(recent_data) - self.min_structure_age):
            is_swing = True
            
            # Check left side
            for j in range(i - period, i):
                if highs[j] >= highs[i]:
                    is_swing = False
                    break
            
            # Check right side
            if is_swing:
                for j in range(i + 1, min(i + period + 1, len(recent_data))):
                    if highs[j] >= highs[i]:
                        is_swing = False
                        break
            
            if is_swing:
                swings.append({
                    'index': i,
                    'price': highs[i],
                    'time': recent_data['time'].iloc[i],
                    'age': len(recent_data) - i - 1
                })
        
        if not swings:
            return None
        
        # Return most recent swing
        return swings[-1]
    
    def find_swing_low(self, data, lookback=None):
        """
        Find most recent valid swing low
        
        Args:
            data: DataFrame with OHLC data
            lookback: Number of bars to look back
            
        Returns:
            dict: Swing low info or None
        """
        if lookback is None:
            lookback = len(data)
        
        recent_data = data.tail(lookback).reset_index(drop=True)
        period = self.swing_period
        
        swings = []
        lows = recent_data['low'].values
        
        for i in range(period, len(recent_data) - self.min_structure_age):
            is_swing = True
            
            # Check left side
            for j in range(i - period, i):
                if lows[j] <= lows[i]:
                    is_swing = False
                    break
            
            # Check right side
            if is_swing:
                for j in range(i + 1, min(i + period + 1, len(recent_data))):
                    if lows[j] <= lows[i]:
                        is_swing = False
                        break
            
            if is_swing:
                swings.append({
                    'index': i,
                    'price': lows[i],
                    'time': recent_data['time'].iloc[i],
                    'age': len(recent_data) - i - 1
                })
        
        if not swings:
            return None
        
        # Return most recent swing
        return swings[-1]
    
    def check_breakout(self, data, structure_level, direction):
        """
        Check if latest candle breaks structure level
        
        Args:
            data: DataFrame with OHLC data
            structure_level: Price level to check
            direction: 'BUY' or 'SELL'
            
        Returns:
            dict: Breakout info or None
        """
        if len(data) == 0:
            return None
        
        latest = data.iloc[-1]
        buffer = self.breakout_buffer_pips * self.pip_size
        
        if direction == 'BUY':
            # Check for upward breakout
            breakout_level = structure_level + buffer
            
            if latest['close'] > breakout_level:
                # Valid breakout - close is beyond structure
                distance_pips = (latest['close'] - structure_level) / self.pip_size
                
                # Check it's not just a wick
                body_high = max(latest['open'], latest['close'])
                if body_high > breakout_level:
                    return {
                        'valid': True,
                        'direction': 'BUY',
                        'breakout_candle': latest,
                        'structure_level': structure_level,
                        'breakout_price': latest['close'],
                        'distance_pips': distance_pips,
                        'time': latest['time']
                    }
        
        elif direction == 'SELL':
            # Check for downward breakout
            breakout_level = structure_level - buffer
            
            if latest['close'] < breakout_level:
                # Valid breakout - close is beyond structure
                distance_pips = (structure_level - latest['close']) / self.pip_size
                
                # Check it's not just a wick
                body_low = min(latest['open'], latest['close'])
                if body_low < breakout_level:
                    return {
                        'valid': True,
                        'direction': 'SELL',
                        'breakout_candle': latest,
                        'structure_level': structure_level,
                        'breakout_price': latest['close'],
                        'distance_pips': distance_pips,
                        'time': latest['time']
                    }
        
        return None
    
    def detect_structure_break(self, m15_data, trend_direction):
        """
        Detect if structure has been broken in trend direction
        
        Args:
            m15_data: DataFrame with M15 candlestick data
            trend_direction: 'BULLISH' or 'BEARISH'
            
        Returns:
            dict: Structure break info or None
        """
        if trend_direction == 'BULLISH':
            # Look for break of swing high
            swing = self.find_swing_high(m15_data)
            
            if swing is None:
                return None
            
            breakout = self.check_breakout(
                m15_data,
                swing['price'],
                'BUY'
            )
            
            if breakout and breakout['valid']:
                return {
                    'type': 'BULLISH_BREAK',
                    'structure': swing,
                    'breakout': breakout
                }
        
        elif trend_direction == 'BEARISH':
            # Look for break of swing low
            swing = self.find_swing_low(m15_data)
            
            if swing is None:
                return None
            
            breakout = self.check_breakout(
                m15_data,
                swing['price'],
                'SELL'
            )
            
            if breakout and breakout['valid']:
                return {
                    'type': 'BEARISH_BREAK',
                    'structure': swing,
                    'breakout': breakout
                }
        
        return None
    
    def check_pullback(self, m15_data, structure_break, 
                       min_retracement_pct=30, max_retracement_pct=70,
                       max_bars=10):
        """
        Check if valid pullback has occurred after breakout
        
        Args:
            m15_data: DataFrame with M15 data
            structure_break: Structure break info from detect_structure_break
            min_retracement_pct: Minimum pullback percentage
            max_retracement_pct: Maximum pullback percentage
            max_bars: Maximum bars to wait for pullback
            
        Returns:
            dict: Pullback info or None
        """
        if structure_break is None:
            return None
        
        breakout_info = structure_break['breakout']
        structure_level = breakout_info['structure_level']
        breakout_price = breakout_info['breakout_price']
        direction = breakout_info['direction']
        
        # Get candles after breakout
        breakout_time = breakout_info['time']
        after_breakout = m15_data[m15_data['time'] > breakout_time].head(max_bars)
        
        if len(after_breakout) == 0:
            return None
        
        # Calculate breakout leg size
        leg_size = abs(breakout_price - structure_level)
        
        if direction == 'BUY':
            # For bullish breakout, check for pullback down
            min_pullback_level = breakout_price - (leg_size * max_retracement_pct / 100)
            max_pullback_level = breakout_price - (leg_size * min_retracement_pct / 100)
            
            # Find lowest low in pullback period
            pullback_low = after_breakout['low'].min()
            
            # Check if pullback is within valid range
            if min_pullback_level <= pullback_low <= max_pullback_level:
                # Check that structure wasn't violated
                if pullback_low > structure_level:
                    retracement_pct = ((breakout_price - pullback_low) / leg_size) * 100
                    
                    return {
                        'valid': True,
                        'direction': 'BUY',
                        'pullback_low': pullback_low,
                        'retracement_pct': retracement_pct,
                        'bars_count': len(after_breakout)
                    }
        
        elif direction == 'SELL':
            # For bearish breakout, check for pullback up
            min_pullback_level = breakout_price + (leg_size * min_retracement_pct / 100)
            max_pullback_level = breakout_price + (leg_size * max_retracement_pct / 100)
            
            # Find highest high in pullback period
            pullback_high = after_breakout['high'].max()
            
            # Check if pullback is within valid range
            if min_pullback_level <= pullback_high <= max_pullback_level:
                # Check that structure wasn't violated
                if pullback_high < structure_level:
                    retracement_pct = ((pullback_high - breakout_price) / leg_size) * 100
                    
                    return {
                        'valid': True,
                        'direction': 'SELL',
                        'pullback_high': pullback_high,
                        'retracement_pct': retracement_pct,
                        'bars_count': len(after_breakout)
                    }
        
        return None
