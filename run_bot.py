"""
Main Trading Bot Runner
Structure-Based Multi-Timeframe Trading Robot
"""

import sys
import os
import time
from datetime import datetime
import pytz
import MetaTrader5 as mt5

# Add parent directory to path for imports (to access utils module)
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from config import (
    MT5_CONFIG, TIMEFRAME_CONFIG, TREND_CONFIG, STRUCTURE_CONFIG,
    PULLBACK_CONFIG, ENTRY_CONFIG, RISK_CONFIG, POSITION_CONFIG,
    LOG_CONFIG, TRADING_HOURS, PIP_SIZE
)

from core import (
    DataLoader, TimeframeBuilder, TrendAnalyzer, StructureDetector,
    SignalGenerator, RiskManager, PositionManager, ExecutionLogger,
    TradeRecorder
)

# Import MT5Connector
try:
    # Try local MT5Connector first
    from mt5_connector import MT5Connector
except ImportError:
    try:
        # Try from utils directory (parent)
        from utils.mt5_connector import MT5Connector
    except ImportError:
        print("⚠️ Warning: MT5Connector not found. Using basic MT5 operations.")
        MT5Connector = None


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self):
        """Initialize trading bot"""
        self.iran_tz = pytz.timezone('Asia/Tehran')
        
        # Initialize logger
        self.logger = ExecutionLogger(
            log_directory=LOG_CONFIG['log_directory'],
            enabled=LOG_CONFIG['execution_log_enabled'],
            log_level=LOG_CONFIG['log_level']
        )
        
        # Initialize trade recorder
        self.recorder = TradeRecorder(
            log_directory=LOG_CONFIG['log_directory'],
            csv_filename=LOG_CONFIG['trades_csv'],
            enabled=LOG_CONFIG['trade_recording_enabled']
        )
        
        # Initialize MT5 connector if available
        if MT5Connector:
            self.mt5_connector = MT5Connector()
        else:
            self.mt5_connector = None
        
        # Initialize components
        self.data_loader = DataLoader(
            symbol=MT5_CONFIG['symbol'],
            lookback_bars=TIMEFRAME_CONFIG['lookback_bars']
        )
        
        self.trend_analyzer = TrendAnalyzer(
            ema_period=TREND_CONFIG['ema_period'],
            min_swing_points=TREND_CONFIG['min_swing_points'],
            lookback_bars=TREND_CONFIG['swing_detection_bars']
        )
        
        self.structure_detector = StructureDetector(
            breakout_buffer_pips=STRUCTURE_CONFIG['breakout_buffer_pips'],
            swing_period=STRUCTURE_CONFIG['swing_detection_period'],
            min_structure_age=STRUCTURE_CONFIG['min_structure_age_bars'],
            pip_size=PIP_SIZE
        )
        
        self.signal_generator = SignalGenerator(
            confirmation_type=ENTRY_CONFIG['confirmation_type'],
            rejection_body_ratio=ENTRY_CONFIG['rejection_body_ratio'],
            consolidation_bars=ENTRY_CONFIG['consolidation_bars']
        )
        
        self.risk_manager = RiskManager(
            min_sl_pips=RISK_CONFIG['min_sl_pips'],
            max_sl_pips=RISK_CONFIG['max_sl_pips'],
            sl_buffer_pips=RISK_CONFIG['sl_buffer_pips'],
            min_rr=RISK_CONFIG['min_risk_reward'],
            risk_pct=RISK_CONFIG['risk_per_trade_pct'],
            pip_size=PIP_SIZE
        )
        
        self.position_manager = PositionManager(
            symbol=MT5_CONFIG['symbol'],
            max_positions=POSITION_CONFIG['max_positions'],
            move_to_be_at_r=RISK_CONFIG['move_to_be_at_R'],
            partial_close_enabled=POSITION_CONFIG['partial_close_enabled'],
            partial_close_at_r=POSITION_CONFIG['partial_close_at_R'],
            partial_close_pct=POSITION_CONFIG['partial_close_pct'],
            pip_size=PIP_SIZE
        )
        
        self.running = False
        
    def initialize_mt5(self):
        """Initialize MT5 connection"""
        if self.mt5_connector:
            return self.mt5_connector.initialize()
        else:
            if not mt5.initialize():
                self.logger.error("MT5 initialization failed")
                return False
            self.logger.info("MT5 connection established")
            return True
    
    def shutdown_mt5(self):
        """Shutdown MT5 connection"""
        if self.mt5_connector:
            self.mt5_connector.shutdown()
        else:
            mt5.shutdown()
    
    def is_trading_time(self):
        """Check if current time is within trading hours"""
        if not TRADING_HOURS['enabled']:
            return True
        
        now = datetime.now(self.iran_tz)
        current_time = now.time()
        
        # Check weekday
        if now.weekday() not in TRADING_HOURS['allowed_weekdays']:
            return False
        
        # Check time
        from datetime import time as dt_time
        start_time = dt_time.fromisoformat(TRADING_HOURS['start'])
        end_time = dt_time.fromisoformat(TRADING_HOURS['end'])
        
        if start_time <= current_time <= end_time:
            return True
        
        return False
    
    def run_trading_cycle(self):
        """Run one complete trading cycle"""
        try:
            # Check if trading time
            if not self.is_trading_time():
                self.logger.debug("Outside trading hours")
                return
            
            # Load M1 data
            m1_data = self.data_loader.load_m1_data()
            
            if not self.data_loader.is_data_valid(m1_data):
                self.logger.error("Invalid M1 data")
                return
            
            self.logger.log_data_loading(len(m1_data), ['M1', 'M5', 'M15', 'H1'])
            
            # Build all timeframes
            tf_builder = TimeframeBuilder(m1_data)
            timeframes = tf_builder.build_all_timeframes()
            
            h1_data = timeframes['H1']
            m15_data = timeframes['M15']
            m5_data = timeframes['M5']
            
            # STEP 1: Analyze trend on H1
            trend_result = self.trend_analyzer.analyze_trend(h1_data)
            self.logger.log_trend_analysis(trend_result)
            
            if trend_result['direction'] == 'NEUTRAL':
                self.logger.log_trade_rejected("H1 trend is NEUTRAL")
                return
            
            # STEP 2: Detect structure break on M15
            structure_break = self.structure_detector.detect_structure_break(
                m15_data,
                trend_result['direction']
            )
            
            self.logger.log_structure_detection(structure_break)
            
            if structure_break is None:
                self.logger.debug("No structure break in trend direction")
                return
            
            # STEP 3: Validate pullback
            pullback_info = self.structure_detector.check_pullback(
                m15_data,
                structure_break,
                min_retracement_pct=PULLBACK_CONFIG['min_retracement_pct'],
                max_retracement_pct=PULLBACK_CONFIG['max_retracement_pct'],
                max_bars=PULLBACK_CONFIG['max_pullback_bars']
            )
            
            self.logger.log_pullback_validation(pullback_info)
            
            if pullback_info is None or not pullback_info.get('valid'):
                self.logger.debug("No valid pullback detected")
                return
            
            # STEP 4: Generate entry signal on M5
            signal_info = self.signal_generator.generate_signal(m5_data, pullback_info)
            
            self.logger.log_signal_generation(signal_info)
            
            if signal_info is None or not signal_info.get('valid'):
                self.logger.debug("No entry signal on M5")
                return
            
            # STEP 5: Check if can open position
            if not self.position_manager.can_open_position():
                self.logger.log_trade_rejected("Max positions limit reached")
                return
            
            # Get current tick
            tick_data = self.data_loader.get_latest_tick()
            
            if tick_data is None:
                self.logger.error("Failed to get tick data")
                return
            
            # Calculate entry price
            entry_price = self.signal_generator.calculate_entry_price(
                signal_info,
                tick_data
            )
            
            # STEP 6: Calculate stop loss
            sl_info = self.risk_manager.calculate_stop_loss(signal_info, entry_price)
            
            if not sl_info.get('valid'):
                self.logger.log_trade_rejected(sl_info.get('reason', 'Invalid SL'))
                return
            
            # STEP 7: Calculate take profit
            tp_info = self.risk_manager.calculate_take_profit(
                signal_info,
                entry_price,
                sl_info,
                m15_data
            )
            
            if not tp_info.get('valid'):
                self.logger.log_trade_rejected("Invalid TP")
                return
            
            # Final validation
            trade_validation = self.risk_manager.validate_trade(
                signal_info,
                entry_price,
                sl_info,
                tp_info
            )
            
            if not trade_validation.get('valid'):
                self.logger.log_trade_rejected(trade_validation.get('reason'))
                return
            
            # Open position
            result = self.position_manager.open_position(
                direction=signal_info['direction'],
                entry_price=entry_price,
                sl_price=sl_info['sl_price'],
                tp_price=tp_info['tp_price'],
                volume=MT5_CONFIG['lot_size'],
                magic_number=MT5_CONFIG['magic_number'],
                comment="Structure-based entry",
                mt5_connector=self.mt5_connector
            )
            
            if result.get('success'):
                self.logger.log_order_opened(
                    direction=signal_info['direction'],
                    entry=entry_price,
                    sl=sl_info['sl_price'],
                    tp=tp_info['tp_price'],
                    volume=MT5_CONFIG['lot_size'],
                    ticket=result.get('ticket')
                )
            else:
                self.logger.log_order_failed(
                    direction=signal_info['direction'],
                    reason=result.get('reason')
                )
            
        except Exception as e:
            self.logger.log_error_exception(e)
    
    def update_positions(self):
        """Update existing positions (move to BE, etc.)"""
        try:
            actions = self.position_manager.update_position_management(
                mt5_connector=self.mt5_connector
            )
            
            for action in actions:
                if action['action'] == 'moved_to_be':
                    self.logger.log_sl_tp_modification(
                        ticket=action['ticket'],
                        new_sl=action['new_sl']
                    )
        
        except Exception as e:
            self.logger.log_error_exception(e)
    
    def start(self, interval_seconds=60):
        """
        Start the trading bot
        
        Args:
            interval_seconds: Seconds between cycles
        """
        self.logger.log_bot_start()
        
        if not self.initialize_mt5():
            self.logger.error("Failed to initialize MT5")
            return
        
        self.running = True
        
        print("✅ Trading Bot Started")
        print(f"Symbol: {MT5_CONFIG['symbol']}")
        print(f"Check interval: {interval_seconds}s")
        print(f"Trading hours: {TRADING_HOURS['start']} - {TRADING_HOURS['end']}")
        print(f"Allowed weekdays: {TRADING_HOURS['allowed_weekdays']}")
        print("Press Ctrl+C to stop\n")
        
        try:
            while self.running:
                # Run trading cycle
                self.run_trading_cycle()
                
                # Update existing positions
                self.update_positions()
                
                # Clean up closed positions
                self.position_manager.remove_closed_positions()
                
                self.logger.log_cycle_complete()
                
                # Wait for next cycle
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\n⚠️ Stopping bot...")
            self.stop()
    
    def stop(self):
        """Stop the trading bot"""
        self.running = False
        
        # Close all positions (optional - comment out if you want to keep them)
        # self.position_manager.close_all_positions(self.mt5_connector)
        
        self.logger.log_bot_stop()
        self.shutdown_mt5()
        
        # Print summary
        summary = self.recorder.get_trades_summary()
        print("\n📊 Trading Summary:")
        print(f"Total trades: {summary['total_trades']}")
        print(f"Wins: {summary['wins']}")
        print(f"Losses: {summary['losses']}")
        print(f"Win rate: {summary['win_rate']:.1f}%")
        print(f"Total pips: {summary['total_pips']:+.1f}")
        print(f"Total R: {summary['total_r']:+.2f}")
        
        print("\n✅ Bot stopped")


if __name__ == "__main__":
    bot = TradingBot()
    bot.start(interval_seconds=60)  # Check every 60 seconds
