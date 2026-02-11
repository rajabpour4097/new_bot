"""
Data Loader Module
Loads M1 data from MetaTrader5
"""

import MetaTrader5 as mt5
import pandas as pd
import pytz
from datetime import datetime


class DataLoader:
    """Loads historical M1 data from MT5"""
    
    def __init__(self, symbol, lookback_bars=500):
        """
        Initialize DataLoader
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            lookback_bars: Number of M1 bars to load
        """
        self.symbol = symbol
        self.lookback_bars = lookback_bars
        self.iran_tz = pytz.timezone('Asia/Tehran')
        
    def load_m1_data(self):
        """
        Load M1 data from MT5
        
        Returns:
            pd.DataFrame: M1 candlestick data with columns:
                         time, open, high, low, close, volume
        """
        rates = mt5.copy_rates_from_pos(
            self.symbol,
            mt5.TIMEFRAME_M1,
            0,
            self.lookback_bars
        )
        
        if rates is None or len(rates) == 0:
            raise ValueError(f"Failed to load M1 data for {self.symbol}")
        
        df = pd.DataFrame(rates)
        
        # Convert time to Tehran timezone
        df['time'] = pd.to_datetime(df['time'], unit='s', utc=True)
        df['time'] = df['time'].dt.tz_convert(self.iran_tz)
        
        # Rename columns
        df = df.rename(columns={'tick_volume': 'volume'})
        
        # Keep only essential columns
        df = df[['time', 'open', 'high', 'low', 'close', 'volume']]
        
        return df
    
    def get_latest_tick(self):
        """
        Get latest tick data
        
        Returns:
            dict: Latest tick with bid, ask, spread
        """
        tick = mt5.symbol_info_tick(self.symbol)
        
        if not tick:
            return None
        
        spread = (tick.ask - tick.bid) * 10000
        
        return {
            'bid': tick.bid,
            'ask': tick.ask,
            'spread': spread,
            'time': datetime.now(self.iran_tz)
        }
    
    def is_data_valid(self, df):
        """
        Validate loaded data
        
        Args:
            df: DataFrame to validate
            
        Returns:
            bool: True if data is valid
        """
        if df is None or len(df) == 0:
            return False
        
        required_cols = ['time', 'open', 'high', 'low', 'close', 'volume']
        if not all(col in df.columns for col in required_cols):
            return False
        
        # Check for NaN values
        if df[['open', 'high', 'low', 'close']].isna().any().any():
            return False
        
        return True
