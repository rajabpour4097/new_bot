"""
Logger Module
Handles execution logging to text files
"""

import os
from datetime import datetime
import pytz


class ExecutionLogger:
    """Logs all bot execution steps to daily text files"""
    
    def __init__(self, log_directory='logs', enabled=True, log_level='INFO'):
        """
        Initialize ExecutionLogger
        
        Args:
            log_directory: Directory to store log files
            enabled: Enable/disable logging
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.log_directory = log_directory
        self.enabled = enabled
        self.log_level = log_level
        self.iran_tz = pytz.timezone('Asia/Tehran')
        
        # Create log directory if it doesn't exist
        if not os.path.exists(log_directory):
            os.makedirs(log_directory)
        
        self.log_levels = {
            'DEBUG': 0,
            'INFO': 1,
            'WARNING': 2,
            'ERROR': 3
        }
        
        self.current_level = self.log_levels.get(log_level, 1)
        
    def get_log_filename(self):
        """
        Get log filename for current date
        
        Returns:
            str: Log file path
        """
        now = datetime.now(self.iran_tz)
        filename = f"{now.strftime('%Y-%m-%d')}_execution_log.txt"
        return os.path.join(self.log_directory, filename)
    
    def _write_log(self, message, level='INFO'):
        """
        Write message to log file
        
        Args:
            message: Message to log
            level: Log level
        """
        if not self.enabled:
            return
        
        msg_level = self.log_levels.get(level, 1)
        if msg_level < self.current_level:
            return
        
        now = datetime.now(self.iran_tz)
        timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
        
        log_file = self.get_log_filename()
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] [{level}] {message}\n")
    
    def debug(self, message):
        """Log debug message"""
        self._write_log(message, 'DEBUG')
        
    def info(self, message):
        """Log info message"""
        self._write_log(message, 'INFO')
        
    def warning(self, message):
        """Log warning message"""
        self._write_log(message, 'WARNING')
        
    def error(self, message):
        """Log error message"""
        self._write_log(message, 'ERROR')
    
    def log_separator(self):
        """Log separator line"""
        self._write_log('='*80, 'INFO')
    
    def log_bot_start(self):
        """Log bot startup"""
        self.log_separator()
        self.info("Trading Bot Started")
        self.log_separator()
    
    def log_bot_stop(self):
        """Log bot shutdown"""
        self.log_separator()
        self.info("Trading Bot Stopped")
        self.log_separator()
    
    def log_data_loading(self, bars_loaded, timeframes):
        """Log data loading event"""
        self.info(f"Data Loading: {bars_loaded} M1 bars loaded")
        self.info(f"Timeframes built: {', '.join(timeframes)}")
    
    def log_trend_analysis(self, trend_result):
        """Log trend analysis result"""
        self.info(f"H1 Trend Analysis:")
        self.info(f"  Direction: {trend_result['direction']}")
        self.info(f"  EMA Position: {trend_result['ema_position']}")
        self.info(f"  Structure: {trend_result['structure']}")
        self.info(f"  Confidence: {trend_result['confidence']}")
    
    def log_structure_detection(self, structure_break):
        """Log structure break detection"""
        if structure_break:
            self.info(f"M15 Structure Break Detected:")
            self.info(f"  Type: {structure_break['type']}")
            self.info(f"  Level: {structure_break['breakout']['structure_level']:.5f}")
            self.info(f"  Breakout Price: {structure_break['breakout']['breakout_price']:.5f}")
            self.info(f"  Distance: {structure_break['breakout']['distance_pips']:.1f} pips")
        else:
            self.debug("No structure break detected")
    
    def log_pullback_validation(self, pullback_info):
        """Log pullback validation"""
        if pullback_info and pullback_info.get('valid'):
            self.info(f"Pullback Validated:")
            self.info(f"  Direction: {pullback_info['direction']}")
            self.info(f"  Retracement: {pullback_info['retracement_pct']:.1f}%")
            self.info(f"  Bars: {pullback_info['bars_count']}")
        else:
            self.debug("No valid pullback detected")
    
    def log_signal_generation(self, signal_info):
        """Log signal generation"""
        if signal_info and signal_info.get('valid'):
            self.info(f"Entry Signal Generated:")
            self.info(f"  Direction: {signal_info['direction']}")
            self.info(f"  Price: {signal_info['signal_price']:.5f}")
            self.info(f"  Reason: {signal_info['reason']}")
        else:
            self.debug("No entry signal generated")
    
    def log_trade_rejected(self, reason):
        """Log trade rejection"""
        self.warning(f"Trade REJECTED: {reason}")
    
    def log_order_opened(self, direction, entry, sl, tp, volume, ticket):
        """Log order opening"""
        self.info(f"Order OPENED:")
        self.info(f"  Ticket: {ticket}")
        self.info(f"  Direction: {direction}")
        self.info(f"  Entry: {entry:.5f}")
        self.info(f"  Stop Loss: {sl:.5f}")
        self.info(f"  Take Profit: {tp:.5f}")
        self.info(f"  Volume: {volume}")
    
    def log_order_failed(self, direction, reason):
        """Log order failure"""
        self.error(f"Order FAILED:")
        self.error(f"  Direction: {direction}")
        self.error(f"  Reason: {reason}")
    
    def log_sl_tp_modification(self, ticket, new_sl=None, new_tp=None):
        """Log SL/TP modification"""
        msg = f"Position {ticket} Modified:"
        if new_sl:
            msg += f" SL={new_sl:.5f}"
        if new_tp:
            msg += f" TP={new_tp:.5f}"
        self.info(msg)
    
    def log_position_closed(self, ticket, result_pips, result_r):
        """Log position close"""
        self.info(f"Position CLOSED:")
        self.info(f"  Ticket: {ticket}")
        self.info(f"  Result: {result_pips:+.1f} pips ({result_r:+.2f}R)")
    
    def log_error_exception(self, exception):
        """Log exception"""
        self.error(f"Exception occurred: {str(exception)}")
    
    def log_cycle_complete(self):
        """Log completion of one bot cycle"""
        self.debug("Bot cycle completed")
