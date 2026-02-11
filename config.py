"""
Configuration file for Structure-Based Trading Robot
All trading parameters and settings are defined here
"""

# ========================
# MetaTrader 5 Settings
# ========================
MT5_CONFIG = {
    'symbol': 'EURUSD',
    'lot_size': 0.01,
    'magic_number': 234100,
    'deviation': 20,
    'max_spread': 3.0,
    'min_balance': 100,
}

# ========================
# Multi-Timeframe Settings
# ========================
TIMEFRAME_CONFIG = {
    'source': 'M1',          # Source data timeframe
    'trend_tf': 'H1',        # Trend determination timeframe
    'structure_tf': 'M15',   # Structure detection timeframe
    'entry_tf': 'M5',        # Entry trigger timeframe
    'lookback_bars': 500,    # Number of M1 bars to load
}

# ========================
# Trend Detection (H1)
# ========================
TREND_CONFIG = {
    'ema_period': 50,
    'min_swing_points': 3,   # Minimum swing points to confirm trend
    'swing_detection_bars': 100,  # Bars to look back for swing detection
}

# ========================
# Structure Detection (M15)
# ========================
STRUCTURE_CONFIG = {
    'breakout_buffer_pips': 2.0,    # Minimum pips beyond structure for valid breakout
    'swing_detection_period': 20,    # Period for detecting swing highs/lows
    'min_structure_age_bars': 5,     # Minimum age of structure point (avoid noise)
}

# ========================
# Pullback Validation
# ========================
PULLBACK_CONFIG = {
    'min_retracement_pct': 30,       # Minimum pullback percentage (30%)
    'max_retracement_pct': 70,       # Maximum pullback percentage (70%)
    'max_pullback_bars': 10,         # Maximum bars to wait for pullback
    'momentum_threshold': 0.3,       # Threshold for slowing momentum detection
}

# ========================
# Entry Confirmation (M5)
# ========================
ENTRY_CONFIG = {
    'confirmation_type': 'rejection',  # 'rejection' or 'consolidation'
    'rejection_body_ratio': 0.6,       # Body must be > 60% of total candle
    'consolidation_bars': 3,           # Number of bars for consolidation pattern
}

# ========================
# Risk Management
# ========================
RISK_CONFIG = {
    'min_sl_pips': 3.0,              # Minimum stop loss in pips
    'max_sl_pips': 25.0,             # Maximum stop loss in pips
    'sl_buffer_pips': 2.0,           # Buffer beyond pullback extreme
    'min_risk_reward': 1.5,          # Minimum RR ratio
    'risk_per_trade_pct': 0.01,      # Risk 1% per trade
    'move_to_be_at_R': 1.0,          # Move to breakeven at 1R
}

# ========================
# Position Management
# ========================
POSITION_CONFIG = {
    'partial_close_enabled': True,
    'partial_close_at_R': 1.5,       # Close partial at 1.5R
    'partial_close_pct': 50,         # Close 50% of position
    'max_positions': 1,              # Maximum concurrent positions
}

# ========================
# Logging Settings
# ========================
LOG_CONFIG = {
    'execution_log_enabled': True,
    'trade_recording_enabled': True,
    'log_directory': 'logs',
    'execution_log_format': '{date}_execution_log.txt',
    'trades_csv': 'live_trades.csv',
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
}

# ========================
# Trading Hours (Tehran Time)
# ========================
TRADING_HOURS = {
    'enabled': True,
    'start': '00:00',
    'end': '23:59',
    'allowed_weekdays': [0, 1, 2, 3, 4],  # Monday to Friday (24/5 trading)
}

# ========================
# Calculated Constants
# ========================
PIP_SIZE = 0.0001  # For EURUSD (4-digit broker: 0.01, 5-digit broker: 0.0001)
