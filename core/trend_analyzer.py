"""
Trend Analyzer Module
Determines trend direction on H1 timeframe
"""

import pandas as pd
import numpy as np


class TrendAnalyzer:
    """Analyzes trend on H1 timeframe"""
    
    def __init__(self, ema_period=50, min_swing_points=3, lookback_bars=100):
        """
        Initialize TrendAnalyzer
        
        Args:
            ema_period: Period for EMA calculation
            min_swing_points: Minimum swing points to confirm trend
            lookback_bars: Bars to look back for swing detection
        """
        self.ema_period = ema_period
        self.min_swing_points = min_swing_points
        self.lookback_bars = lookback_bars
        
    def calculate_ema(self, data):
        """
        Calculate EMA on data
        
        Args:
            data: DataFrame with 'close' column
            
        Returns:
            pd.Series: EMA values
        """
        return data['close'].ewm(span=self.ema_period, adjust=False).mean()
    
    def detect_swing_highs(self, data, period=5):
        """
        Detect swing high points
        
        Args:
            data: DataFrame with OHLC data
            period: Number of bars on each side to compare
            
        Returns:
            list: List of (index, price) tuples for swing highs
        """
        swings = []
        highs = data['high'].values
        
        for i in range(period, len(data) - period):
            is_swing_high = True
            
            # Check left side
            for j in range(i - period, i):
                if highs[j] >= highs[i]:
                    is_swing_high = False
                    break
            
            # Check right side
            if is_swing_high:
                for j in range(i + 1, i + period + 1):
                    if highs[j] >= highs[i]:
                        is_swing_high = False
                        break
            
            if is_swing_high:
                swings.append((i, highs[i]))
        
        return swings
    
    def detect_swing_lows(self, data, period=5):
        """
        Detect swing low points
        
        Args:
            data: DataFrame with OHLC data
            period: Number of bars on each side to compare
            
        Returns:
            list: List of (index, price) tuples for swing lows
        """
        swings = []
        lows = data['low'].values
        
        for i in range(period, len(data) - period):
            is_swing_low = True
            
            # Check left side
            for j in range(i - period, i):
                if lows[j] <= lows[i]:
                    is_swing_low = False
                    break
            
            # Check right side
            if is_swing_low:
                for j in range(i + 1, i + period + 1):
                    if lows[j] <= lows[i]:
                        is_swing_low = False
                        break
            
            if is_swing_low:
                swings.append((i, lows[i]))
        
        return swings
    
    def check_higher_highs_higher_lows(self, swing_highs, swing_lows):
        """
        Check for series of higher highs and higher lows
        
        Args:
            swing_highs: List of swing high points
            swing_lows: List of swing low points
            
        Returns:
            bool: True if bullish structure detected
        """
        if len(swing_highs) < self.min_swing_points:
            return False
        if len(swing_lows) < self.min_swing_points:
            return False
        
        # Check highs are ascending
        recent_highs = swing_highs[-self.min_swing_points:]
        highs_ascending = all(
            recent_highs[i][1] < recent_highs[i+1][1]
            for i in range(len(recent_highs)-1)
        )
        
        # Check lows are ascending
        recent_lows = swing_lows[-self.min_swing_points:]
        lows_ascending = all(
            recent_lows[i][1] < recent_lows[i+1][1]
            for i in range(len(recent_lows)-1)
        )
        
        return highs_ascending and lows_ascending
    
    def check_lower_lows_lower_highs(self, swing_highs, swing_lows):
        """
        Check for series of lower lows and lower highs
        
        Args:
            swing_highs: List of swing high points
            swing_lows: List of swing low points
            
        Returns:
            bool: True if bearish structure detected
        """
        if len(swing_highs) < self.min_swing_points:
            return False
        if len(swing_lows) < self.min_swing_points:
            return False
        
        # Check highs are descending
        recent_highs = swing_highs[-self.min_swing_points:]
        highs_descending = all(
            recent_highs[i][1] > recent_highs[i+1][1]
            for i in range(len(recent_highs)-1)
        )
        
        # Check lows are descending
        recent_lows = swing_lows[-self.min_swing_points:]
        lows_descending = all(
            recent_lows[i][1] > recent_lows[i+1][1]
            for i in range(len(recent_lows)-1)
        )
        
        return highs_descending and lows_descending
    
    def analyze_trend(self, h1_data):
        """
        Analyze trend on H1 data
        
        Args:
            h1_data: DataFrame with H1 candlestick data
            
        Returns:
            dict: Trend analysis result with keys:
                  - direction: 'BULLISH', 'BEARISH', or 'NEUTRAL'
                  - ema_position: 'ABOVE', 'BELOW', or 'UNCLEAR'
                  - structure: 'HH_HL', 'LL_LH', or 'UNCLEAR'
                  - confidence: 'HIGH', 'MEDIUM', 'LOW'
        """
        if len(h1_data) < self.ema_period + self.lookback_bars:
            return {
                'direction': 'NEUTRAL',
                'ema_position': 'UNCLEAR',
                'structure': 'UNCLEAR',
                'confidence': 'LOW',
                'reason': 'Insufficient data',
                'latest_close': None,
                'latest_ema': None,
                'swing_highs_count': 0,
                'swing_lows_count': 0
            }
        
        # Calculate EMA
        h1_data_copy = h1_data.copy()
        h1_data_copy['ema'] = self.calculate_ema(h1_data_copy)
        
        # Get recent data for analysis
        recent_data = h1_data_copy.tail(self.lookback_bars).reset_index(drop=True)
        
        # Check price position relative to EMA
        latest_close = recent_data['close'].iloc[-1]
        latest_ema = recent_data['ema'].iloc[-1]
        
        if latest_close > latest_ema:
            ema_position = 'ABOVE'
        elif latest_close < latest_ema:
            ema_position = 'BELOW'
        else:
            ema_position = 'UNCLEAR'
        
        # Detect swing points
        swing_highs = self.detect_swing_highs(recent_data)
        swing_lows = self.detect_swing_lows(recent_data)
        
        # Check structure
        is_bullish_structure = self.check_higher_highs_higher_lows(
            swing_highs, swing_lows
        )
        is_bearish_structure = self.check_lower_lows_lower_highs(
            swing_highs, swing_lows
        )
        
        # Determine trend direction
        if is_bullish_structure and ema_position == 'ABOVE':
            direction = 'BULLISH'
            structure = 'HH_HL'
            confidence = 'HIGH'
        elif is_bearish_structure and ema_position == 'BELOW':
            direction = 'BEARISH'
            structure = 'LL_LH'
            confidence = 'HIGH'
        elif is_bullish_structure:
            direction = 'BULLISH'
            structure = 'HH_HL'
            confidence = 'MEDIUM'
        elif is_bearish_structure:
            direction = 'BEARISH'
            structure = 'LL_LH'
            confidence = 'MEDIUM'
        else:
            direction = 'NEUTRAL'
            structure = 'UNCLEAR'
            confidence = 'LOW'
        
        return {
            'direction': direction,
            'ema_position': ema_position,
            'structure': structure,
            'confidence': confidence,
            'latest_close': latest_close,
            'latest_ema': latest_ema,
            'swing_highs_count': len(swing_highs),
            'swing_lows_count': len(swing_lows)
        }
