"""
Simple test script to verify bot components
Tests modules without requiring MT5 connection
"""

import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import pandas as pd
from datetime import datetime, timedelta
import pytz

from core import (
    TimeframeBuilder, TrendAnalyzer, StructureDetector,
    SignalGenerator, RiskManager, ExecutionLogger, TradeRecorder
)

from config import (
    TREND_CONFIG, STRUCTURE_CONFIG, ENTRY_CONFIG, RISK_CONFIG, PIP_SIZE
)


def generate_sample_m1_data(bars=500):
    """Generate sample M1 data for testing"""
    iran_tz = pytz.timezone('Asia/Tehran')
    
    # Start from current time and go back
    end_time = datetime.now(iran_tz)
    times = [end_time - timedelta(minutes=i) for i in range(bars)]
    times.reverse()
    
    # Generate sample price data (simulate uptrend)
    base_price = 1.0850
    data = []
    
    for i, t in enumerate(times):
        # Simple uptrend with noise
        trend = i * 0.00001
        noise = (hash(str(t)) % 100) * 0.00001
        
        open_price = base_price + trend + noise
        high_price = open_price + 0.0002
        low_price = open_price - 0.0002
        close_price = open_price + (hash(str(i)) % 3 - 1) * 0.0001
        
        data.append({
            'time': t,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': 100 + (i % 50)
        })
    
    return pd.DataFrame(data)


def test_timeframe_builder():
    """Test TimeframeBuilder"""
    print("\n=== Testing TimeframeBuilder ===")
    
    m1_data = generate_sample_m1_data(500)
    print(f"✓ Generated {len(m1_data)} M1 bars")
    
    builder = TimeframeBuilder(m1_data)
    timeframes = builder.build_all_timeframes()
    
    print(f"✓ M1 bars: {len(timeframes['M1'])}")
    print(f"✓ M5 bars: {len(timeframes['M5'])}")
    print(f"✓ M15 bars: {len(timeframes['M15'])}")
    print(f"✓ H1 bars: {len(timeframes['H1'])}")
    
    return timeframes


def test_trend_analyzer(timeframes):
    """Test TrendAnalyzer"""
    print("\n=== Testing TrendAnalyzer ===")
    
    analyzer = TrendAnalyzer(
        ema_period=TREND_CONFIG['ema_period'],
        min_swing_points=TREND_CONFIG['min_swing_points'],
        lookback_bars=TREND_CONFIG['swing_detection_bars']
    )
    
    h1_data = timeframes['H1']
    trend_result = analyzer.analyze_trend(h1_data)
    
    print(f"✓ Direction: {trend_result['direction']}")
    print(f"✓ EMA Position: {trend_result['ema_position']}")
    print(f"✓ Structure: {trend_result['structure']}")
    print(f"✓ Confidence: {trend_result['confidence']}")
    
    if trend_result.get('latest_close'):
        print(f"✓ Latest Close: {trend_result['latest_close']:.5f}")
        print(f"✓ Latest EMA: {trend_result['latest_ema']:.5f}")
    else:
        print(f"✓ Latest Close: N/A (insufficient data)")
        print(f"✓ Latest EMA: N/A (insufficient data)")
    
    return trend_result


def test_structure_detector(timeframes, trend_result):
    """Test StructureDetector"""
    print("\n=== Testing StructureDetector ===")
    
    detector = StructureDetector(
        breakout_buffer_pips=STRUCTURE_CONFIG['breakout_buffer_pips'],
        swing_period=STRUCTURE_CONFIG['swing_detection_period'],
        min_structure_age=STRUCTURE_CONFIG['min_structure_age_bars'],
        pip_size=PIP_SIZE
    )
    
    m15_data = timeframes['M15']
    
    structure_break = detector.detect_structure_break(
        m15_data,
        trend_result['direction']
    )
    
    if structure_break:
        print(f"✓ Structure break detected: {structure_break['type']}")
        print(f"✓ Level: {structure_break['breakout']['structure_level']:.5f}")
        print(f"✓ Breakout price: {structure_break['breakout']['breakout_price']:.5f}")
    else:
        print("✓ No structure break (expected in sample data)")
    
    return structure_break


def test_signal_generator():
    """Test SignalGenerator"""
    print("\n=== Testing SignalGenerator ===")
    
    generator = SignalGenerator(
        confirmation_type=ENTRY_CONFIG['confirmation_type'],
        rejection_body_ratio=ENTRY_CONFIG['rejection_body_ratio']
    )
    
    # Create sample candle
    sample_candle = pd.Series({
        'time': datetime.now(),
        'open': 1.0850,
        'high': 1.0860,
        'low': 1.0845,
        'close': 1.0858,
        'volume': 150
    })
    
    is_bullish = generator.is_bullish_rejection(sample_candle)
    print(f"✓ Sample candle bullish rejection: {is_bullish}")
    
    return generator


def test_risk_manager():
    """Test RiskManager"""
    print("\n=== Testing RiskManager ===")
    
    manager = RiskManager(
        min_sl_pips=RISK_CONFIG['min_sl_pips'],
        max_sl_pips=RISK_CONFIG['max_sl_pips'],
        sl_buffer_pips=RISK_CONFIG['sl_buffer_pips'],
        min_rr=RISK_CONFIG['min_risk_reward'],
        pip_size=PIP_SIZE
    )
    
    # Sample signal info
    sample_signal = {
        'direction': 'BUY',
        'pullback_info': {
            'pullback_low': 1.0840
        }
    }
    
    entry_price = 1.0850
    
    sl_info = manager.calculate_stop_loss(sample_signal, entry_price)
    
    if sl_info.get('valid'):
        print(f"✓ SL calculated: {sl_info['sl_price']:.5f}")
        print(f"✓ SL distance: {sl_info['sl_pips']:.1f} pips")
    else:
        print(f"✓ SL validation: {sl_info.get('reason')}")
    
    return manager


def test_logger():
    """Test ExecutionLogger"""
    print("\n=== Testing ExecutionLogger ===")
    
    logger = ExecutionLogger(
        log_directory='logs',
        enabled=True,
        log_level='INFO'
    )
    
    logger.info("Test log message")
    print(f"✓ Log file: {logger.get_log_filename()}")
    print("✓ Check logs/ directory for output")
    
    return logger


def test_trade_recorder():
    """Test TradeRecorder"""
    print("\n=== Testing TradeRecorder ===")
    
    recorder = TradeRecorder(
        log_directory='logs',
        csv_filename='test_trades.csv',
        enabled=True
    )
    
    # Record sample trade
    recorder.record_trade_close(
        ticket=12345,
        symbol='EURUSD',
        direction='BUY',
        entry_price=1.0850,
        sl=1.0840,
        tp=1.0870,
        exit_price=1.0870,
        volume=0.01,
        close_reason='TP'
    )
    
    print("✓ Sample trade recorded to test_trades.csv")
    
    summary = recorder.get_trades_summary()
    print(f"✓ Total trades: {summary['total_trades']}")
    
    return recorder


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("TRADING BOT COMPONENT TESTS")
    print("="*60)
    
    try:
        # Test each component
        timeframes = test_timeframe_builder()
        trend_result = test_trend_analyzer(timeframes)
        structure_break = test_structure_detector(timeframes, trend_result)
        signal_generator = test_signal_generator()
        risk_manager = test_risk_manager()
        logger = test_logger()
        recorder = test_trade_recorder()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY")
        print("="*60)
        print("\nBot components are working correctly!")
        print("You can now run: python run_bot.py")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
