"""
Timeframe Builder Module
Dynamically builds higher timeframes from M1 data
"""

import pandas as pd


class TimeframeBuilder:
    """Builds M5, M15, H1 from M1 data"""
    
    TIMEFRAME_MINUTES = {
        'M1': 1,
        'M5': 5,
        'M15': 15,
        'H1': 60,
    }
    
    def __init__(self, m1_data):
        """
        Initialize TimeframeBuilder
        
        Args:
            m1_data: DataFrame with M1 candlestick data
        """
        self.m1_data = m1_data.copy()
        self.m1_data.set_index('time', inplace=True)
        
    def build_timeframe(self, timeframe):
        """
        Build specific timeframe from M1 data
        
        Args:
            timeframe: Target timeframe ('M5', 'M15', 'H1')
            
        Returns:
            pd.DataFrame: Resampled data for target timeframe
        """
        if timeframe not in self.TIMEFRAME_MINUTES:
            raise ValueError(f"Unsupported timeframe: {timeframe}")
        
        minutes = self.TIMEFRAME_MINUTES[timeframe]
        rule = f'{minutes}min'  # min = minute frequency
        
        # Resample M1 to target timeframe
        resampled = self.m1_data.resample(rule).agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()
        
        resampled.reset_index(inplace=True)
        
        return resampled
    
    def build_all_timeframes(self):
        """
        Build all required timeframes
        
        Returns:
            dict: Dictionary with keys 'M1', 'M5', 'M15', 'H1'
        """
        return {
            'M1': self.m1_data.reset_index(),
            'M5': self.build_timeframe('M5'),
            'M15': self.build_timeframe('M15'),
            'H1': self.build_timeframe('H1'),
        }
    
    def get_latest_candle(self, timeframe):
        """
        Get latest complete candle for timeframe
        
        Args:
            timeframe: Target timeframe
            
        Returns:
            pd.Series: Latest candle data
        """
        df = self.build_timeframe(timeframe)
        
        if len(df) == 0:
            return None
        
        return df.iloc[-1]
    
    def align_data(self, data_dict):
        """
        Align all timeframes to same ending time
        
        Args:
            data_dict: Dictionary of timeframe data
            
        Returns:
            dict: Aligned data
        """
        # Find latest common time
        latest_times = {
            tf: df['time'].max() 
            for tf, df in data_dict.items()
        }
        
        # Use M1 as reference
        ref_time = latest_times['M1']
        
        # Filter all timeframes to not exceed M1 latest time
        aligned = {}
        for tf, df in data_dict.items():
            aligned[tf] = df[df['time'] <= ref_time].copy()
        
        return aligned
