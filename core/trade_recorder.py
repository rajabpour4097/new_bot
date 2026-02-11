"""
Trade Recorder Module
Records executed trades to CSV file
"""

import os
import csv
from datetime import datetime
import pytz


class TradeRecorder:
    """Records all executed trades to CSV"""
    
    def __init__(self, log_directory='logs', csv_filename='live_trades.csv',
                 enabled=True):
        """
        Initialize TradeRecorder
        
        Args:
            log_directory: Directory to store CSV file
            csv_filename: Name of CSV file
            enabled: Enable/disable recording
        """
        self.log_directory = log_directory
        self.csv_path = os.path.join(log_directory, csv_filename)
        self.enabled = enabled
        self.iran_tz = pytz.timezone('Asia/Tehran')
        
        # Create log directory if it doesn't exist
        if not os.path.exists(log_directory):
            os.makedirs(log_directory)
        
        # Initialize CSV file with headers if it doesn't exist
        self._initialize_csv()
    
    def _initialize_csv(self):
        """Initialize CSV file with headers"""
        if not os.path.exists(self.csv_path):
            headers = [
                'date_time_open',
                'date_time_close',
                'symbol',
                'direction',
                'entry_price',
                'stop_loss',
                'take_profit',
                'exit_price',
                'volume',
                'result_pips',
                'result_r',
                'close_reason',
                'ticket'
            ]
            
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
    
    def record_trade_open(self, ticket, direction, entry_price, sl, tp, volume):
        """
        Record trade opening (partial record)
        
        Args:
            ticket: Order ticket number
            direction: 'BUY' or 'SELL'
            entry_price: Entry price
            sl: Stop loss price
            tp: Take profit price
            volume: Position volume
        """
        # Store in memory for now - will record full trade when closed
        pass
    
    def record_trade_close(self, ticket, symbol, direction, entry_price, sl, tp,
                          exit_price, volume, open_time=None, close_time=None,
                          close_reason=''):
        """
        Record complete trade to CSV
        
        Args:
            ticket: Order ticket number
            symbol: Trading symbol
            direction: 'BUY' or 'SELL'
            entry_price: Entry price
            sl: Stop loss price
            tp: Take profit price
            exit_price: Exit price
            volume: Position volume
            open_time: Trade open time (datetime)
            close_time: Trade close time (datetime)
            close_reason: Reason for close ('TP', 'SL', 'MANUAL', etc.)
        """
        if not self.enabled:
            return
        
        # Calculate results
        sl_distance = abs(entry_price - sl)
        
        if direction == 'BUY':
            result_pips = (exit_price - entry_price) / 0.0001
            result_r = (exit_price - entry_price) / sl_distance if sl_distance > 0 else 0
        else:  # SELL
            result_pips = (entry_price - exit_price) / 0.0001
            result_r = (entry_price - exit_price) / sl_distance if sl_distance > 0 else 0
        
        # Format timestamps
        if open_time is None:
            open_time = datetime.now(self.iran_tz)
        if close_time is None:
            close_time = datetime.now(self.iran_tz)
        
        open_str = open_time.strftime('%Y-%m-%d %H:%M:%S')
        close_str = close_time.strftime('%Y-%m-%d %H:%M:%S')
        
        # Write to CSV
        row = [
            open_str,
            close_str,
            symbol,
            direction,
            f"{entry_price:.5f}",
            f"{sl:.5f}",
            f"{tp:.5f}",
            f"{exit_price:.5f}",
            f"{volume:.2f}",
            f"{result_pips:.1f}",
            f"{result_r:.2f}",
            close_reason,
            ticket
        ]
        
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)
    
    def get_trades_summary(self):
        """
        Get summary of recorded trades
        
        Returns:
            dict: Summary statistics
        """
        if not os.path.exists(self.csv_path):
            return {
                'total_trades': 0,
                'wins': 0,
                'losses': 0,
                'win_rate': 0.0,
                'total_pips': 0.0,
                'total_r': 0.0
            }
        
        trades = []
        with open(self.csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            trades = list(reader)
        
        if not trades:
            return {
                'total_trades': 0,
                'wins': 0,
                'losses': 0,
                'win_rate': 0.0,
                'total_pips': 0.0,
                'total_r': 0.0
            }
        
        total_trades = len(trades)
        wins = sum(1 for t in trades if float(t.get('result_r', 0)) > 0)
        losses = total_trades - wins
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0.0
        
        total_pips = sum(float(t.get('result_pips', 0)) for t in trades)
        total_r = sum(float(t.get('result_r', 0)) for t in trades)
        
        return {
            'total_trades': total_trades,
            'wins': wins,
            'losses': losses,
            'win_rate': win_rate,
            'total_pips': total_pips,
            'total_r': total_r
        }
