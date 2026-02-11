# Quick Start Guide

## 🚀 Fast Setup (5 minutes)

### Step 1: Verify Requirements
```bash
# Make sure you have:
# - MetaTrader 5 installed and logged in
# - Python 3.8+ installed
# - AutoTrading enabled in MT5
```

### Step 2: Install Dependencies
```bash
cd trading_bot
pip install -r requirements.txt
```

### Step 3: Test Components (Optional but Recommended)
```bash
python test_components.py
```

This will verify all modules are working correctly without connecting to MT5.

### Step 4: Run the Bot
```bash
python run_bot.py
```

That's it! The bot is now running.

## 📊 What Happens Next?

The bot will:
1. ✅ Connect to MT5
2. ✅ Load M1 data every 60 seconds
3. ✅ Analyze H1 trend
4. ✅ Detect M15 structure breaks
5. ✅ Wait for pullbacks
6. ✅ Look for M5 entry signals
7. ✅ Open positions when all conditions align
8. ✅ Manage positions (move to breakeven at 1R)
9. ✅ Log everything to `logs/YYYY-MM-DD_execution_log.txt`
10. ✅ Record trades to `logs/live_trades.csv`

## 🕐 Trading Schedule

Default settings (Tehran Time):
- **Active hours**: 09:00 - 18:00
- **Active days**: Monday, Tuesday, Wednesday
- **Symbol**: EURUSD
- **Check interval**: Every 60 seconds

## 📝 Monitor Activity

### Real-time Logs
```bash
# Watch execution log in real-time (Windows)
Get-Content logs\2025-02-11_execution_log.txt -Wait

# Or manually open the file
notepad logs\2025-02-11_execution_log.txt
```

### Check Trades
```bash
# Open trades CSV
notepad logs\live_trades.csv
```

## 🛑 Stop the Bot

Press `Ctrl+C` in the terminal.

The bot will:
- Stop gracefully
- Show trading summary
- Close MT5 connection
- Keep existing positions open

## ⚙️ Quick Customization

### Change Trading Hours
Edit `config.py`:
```python
TRADING_HOURS = {
    'start': '10:00',  # Your start time
    'end': '20:00',    # Your end time
}
```

### Change Lot Size
```python
MT5_CONFIG = {
    'lot_size': 0.02,  # Increase to 0.02
}
```

### Change Risk Per Trade
```python
RISK_CONFIG = {
    'risk_per_trade_pct': 0.02,  # Risk 2% instead of 1%
}
```

## 🔍 Troubleshooting

### "MT5 initialization failed"
- Open MetaTrader 5
- Login to your account
- Enable AutoTrading (green button in toolbar)

### "No trades opening"
- Check `logs/` files for rejection reasons
- Most common: Outside trading hours or no valid setup

### "Module not found"
- Run: `pip install -r requirements.txt`
- Make sure you're in the `trading_bot/` directory

## 📈 Expected Behavior

The bot is **selective**. It will:
- ❌ Reject most setups (this is normal!)
- ✅ Only trade when ALL conditions align
- 🎯 Focus on high-quality structure-based entries

Don't expect trades every hour. Good setups may occur:
- A few times per day
- Or less, depending on market structure

## 🔒 Safety Features

Built-in protections:
- Maximum 1 position at a time
- Stop loss: 3-25 pips (structural)
- Minimum 1.5 R/R ratio
- Auto breakeven at 1R profit
- Trading hours restriction
- Spread filter (max 3 pips)

## 📚 Learn More

- Full documentation: `README.md`
- Configuration guide: `config.py`
- Module details: `core/` directory

## ✅ Success Checklist

- [ ] MT5 is running and logged in
- [ ] AutoTrading is enabled
- [ ] Dependencies installed (`pip install`)
- [ ] Test passed (`python test_components.py`)
- [ ] Bot started (`python run_bot.py`)
- [ ] Logs directory created
- [ ] Execution log is being written
- [ ] No errors in terminal

**You're ready to trade!** 🎉

Monitor the logs and let the bot do its work. It will only trade when proper structure-based setups appear.
