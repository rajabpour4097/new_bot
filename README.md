# Structure-Based Trading Robot

A professional, modular trading robot for EURUSD based on multi-timeframe structure analysis.

## Overview

This robot implements a complete structure-based trading strategy:
- **Multi-timeframe analysis**: Uses M1 data to build M5, M15, and H1 timeframes
- **Trend following**: Only trades in direction of H1 trend
- **Structure breaks**: Detects breakouts on M15 timeframe
- **Pullback validation**: Waits for proper pullback into broken structure
- **M5 confirmation**: Entry triggered by rejection candle or consolidation break
- **Dynamic risk management**: Structural stop loss and take profit levels

## Project Structure

```
trading_bot/
├── core/                           # Core trading modules
│   ├── data_loader.py              # Loads M1 data from MT5
│   ├── timeframe_builder.py        # Builds higher timeframes from M1
│   ├── trend_analyzer.py           # Analyzes H1 trend (EMA + structure)
│   ├── structure_detector.py       # Detects M15 structure breaks
│   ├── signal_generator.py         # Generates M5 entry signals
│   ├── risk_manager.py             # Calculates SL/TP levels
│   ├── position_manager.py         # Manages open positions
│   ├── logger.py                   # Execution logging system
│   └── trade_recorder.py           # Records trades to CSV
├── config.py                       # All configurable parameters
├── run_bot.py                      # Main bot runner
└── logs/                           # Log files (created automatically)
    ├── YYYY-MM-DD_execution_log.txt
    └── live_trades.csv
```

## Installation

### Requirements

- Python 3.8+
- MetaTrader 5 terminal
- Required packages:
  ```bash
  pip install MetaTrader5 pandas pytz
  ```

### Setup

1. Make sure MetaTrader 5 is installed and logged in
2. Ensure AutoTrading is enabled in MT5
3. Copy `utils/mt5_connector.py` and `utils/metatrader5_config.py` from your existing project to the parent directory

## Configuration

All settings are in `config.py`:

### MT5 Settings
- Symbol: EURUSD
- Lot size: 0.01
- Magic number: 234100
- Max spread: 3.0 pips

### Trading Parameters
- **Trend detection**: 50 EMA on H1
- **Structure break**: Minimum 2 pips beyond level
- **Pullback**: 30-70% retracement
- **Stop loss**: 3-25 pips (structural)
- **Take profit**: Minimum 1.5 R/R

### Trading Hours (Tehran Time)
- Start: 09:00
- End: 18:00
- Allowed weekdays: Monday, Tuesday, Wednesday (0, 1, 2)

## Usage

### Run the Bot

```bash
cd trading_bot
python run_bot.py
```

The bot will:
1. Connect to MT5
2. Load M1 data every 60 seconds
3. Analyze trend, structure, and signals
4. Open positions when all conditions are met
5. Manage existing positions (move to BE at 1R)
6. Log all activity to daily text files
7. Record trades to CSV

### Stop the Bot

Press `Ctrl+C` to stop gracefully. The bot will:
- Stop opening new positions
- Keep existing positions open (optional)
- Show trading summary
- Close MT5 connection

## Logging

### Execution Log
Location: `logs/YYYY-MM-DD_execution_log.txt`

Contains step-by-step execution details:
- Data loading events
- H1 trend analysis results
- M15 structure detection
- Pullback validation
- M5 signal generation
- Trade rejections (with reasons)
- Order openings/closings
- SL/TP modifications

Example:
```
[2025-02-11 14:32:10] [INFO] H1 Trend Analysis:
[2025-02-11 14:32:10] [INFO]   Direction: BULLISH
[2025-02-11 14:32:10] [INFO]   EMA Position: ABOVE
[2025-02-11 14:32:10] [INFO]   Structure: HH_HL
[2025-02-11 14:32:10] [INFO]   Confidence: HIGH
[2025-02-11 14:32:15] [INFO] M15 Structure Break Detected:
[2025-02-11 14:32:15] [INFO]   Type: BULLISH_BREAK
[2025-02-11 14:32:15] [INFO]   Level: 1.08540
[2025-02-11 14:32:15] [INFO]   Breakout Price: 1.08562
[2025-02-11 14:32:15] [INFO]   Distance: 2.2 pips
```

### Trade Recording
Location: `logs/live_trades.csv`

CSV file with all executed trades:
- Columns: date_time_open, date_time_close, symbol, direction, entry_price, stop_loss, take_profit, exit_price, volume, result_pips, result_r, close_reason, ticket

## Trading Logic Flow

1. **Load Data**: Load 500 M1 bars from MT5
2. **Build Timeframes**: Create M5, M15, H1 from M1 data
3. **Trend Check**: Analyze H1 for BULLISH/BEARISH trend
   - Must have higher highs + higher lows (or lower lows + lower highs)
   - Price must be above/below 50 EMA
   - If NEUTRAL → skip
4. **Structure Detection**: Look for M15 structure break in trend direction
   - Candle must close beyond swing high/low + 2 pips
   - Not just a wick
5. **Pullback Validation**: Wait for pullback
   - Must retrace 30-70% of breakout leg
   - Must not violate original structure
6. **Entry Signal**: M5 confirmation
   - Bullish/bearish rejection candle (body > 60% of range)
   - OR consolidation break
7. **Risk Calculation**:
   - SL: Below/above pullback extreme + 2 pips buffer
   - Reject if SL < 3 pips or > 25 pips
   - TP: Next M15 structure level (minimum 1.5 R/R)
8. **Open Position**: Send order to MT5
9. **Position Management**:
   - Move SL to breakeven at 1R profit
   - (Optional) Partial close at 1.5R

## Key Features

✅ **Clean Architecture**: Fully modular, professional code structure  
✅ **Multi-Timeframe**: Dynamic timeframe building from M1 source  
✅ **Structure-Based**: No indicators except EMA for trend  
✅ **Real-Time Ready**: Works in live trading mode  
✅ **Comprehensive Logging**: Full traceability of all decisions  
✅ **Trade Recording**: CSV export for analysis  
✅ **Risk Management**: Dynamic, structural stop loss  
✅ **Position Management**: Breakeven and partial close  
✅ **Configurable**: All parameters in one config file  

## Customization

### Adjust Trading Hours
Edit `config.py`:
```python
TRADING_HOURS = {
    'enabled': True,
    'start': '10:00',  # Change start time
    'end': '20:00',    # Change end time
    'allowed_weekdays': [0, 1, 2, 3, 4],  # Mon-Fri
}
```

### Change Risk Settings
```python
RISK_CONFIG = {
    'min_sl_pips': 5.0,              # Increase minimum SL
    'max_sl_pips': 30.0,             # Increase maximum SL
    'min_risk_reward': 2.0,          # Require 2:1 R/R
    'risk_per_trade_pct': 0.02,      # Risk 2% per trade
}
```

### Modify Entry Confirmation
```python
ENTRY_CONFIG = {
    'confirmation_type': 'consolidation',  # Use consolidation instead of rejection
    'consolidation_bars': 5,               # Wider consolidation pattern
}
```

## Testing

Before running live:

1. **Backtest mode**: Create a backtest version that processes historical data
2. **Paper trading**: Test with demo account first
3. **Review logs**: Check execution logs for logic correctness
4. **Verify trades**: Analyze recorded trades in CSV

## Troubleshooting

### Bot won't start
- Check MT5 is running and logged in
- Enable AutoTrading in MT5
- Verify Python packages are installed

### No trades opening
- Check execution logs for rejection reasons
- Verify trading hours match your timezone
- Ensure M1 data is available for EURUSD

### Orders rejected
- Check account balance > min_balance
- Verify symbol is EURUSD
- Check spread is under max_spread
- Review MT5 error messages in logs

## Architecture Benefits

- **Separation of Concerns**: Each module has single responsibility
- **Testability**: Easy to unit test individual components
- **Maintainability**: Changes isolated to specific modules
- **Extensibility**: Easy to add new features or strategies
- **Readability**: Clear, documented code structure

## Future Enhancements

Potential improvements:
- [ ] Backtest mode with historical data replay
- [ ] Multiple symbol support
- [ ] Telegram notifications
- [ ] Performance dashboard
- [ ] Machine learning integration for signal filtering
- [ ] Advanced partial close strategies
- [ ] Multi-strategy support

## License

For personal use. Modify and extend as needed.

## Support

Review execution logs in `logs/` directory for detailed troubleshooting.

---

**Ready to Run**: Execute `python run_bot.py` to start trading!
