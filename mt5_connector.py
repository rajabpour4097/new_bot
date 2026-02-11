"""
MT5 Connector for Trading Bot
Simplified version for structure-based trading
"""

import MetaTrader5 as mt5
from datetime import datetime
import pytz
from config import MT5_CONFIG


class MT5Connector:
    """Simplified MT5 connector for trading operations"""
    
    def __init__(self):
        self.iran_tz = pytz.timezone('Asia/Tehran')
        self.utc_tz = pytz.UTC
        self.symbol = MT5_CONFIG['symbol']
        self.magic = MT5_CONFIG['magic_number']
        self.deviation = MT5_CONFIG['deviation']
        
    def initialize(self):
        """Initialize MT5 connection"""
        if not mt5.initialize():
            print("❌ MT5 initialize failed:", mt5.last_error())
            return False
        print("✅ MT5 connection established")
        return True
    
    def shutdown(self):
        """Shutdown MT5 connection"""
        mt5.shutdown()
    
    def open_buy_position(self, tick, sl, tp, comment="", volume=None, risk_pct=None):
        """
        Open BUY position
        
        Args:
            tick: Current tick data
            sl: Stop loss price
            tp: Take profit price
            comment: Order comment
            volume: Position volume (required)
            risk_pct: Not used in simplified version
            
        Returns:
            Order result
        """
        if volume is None:
            print("❌ Volume is required")
            return None
        
        entry = tick.ask
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_BUY,
            "price": entry,
            "sl": float(sl),
            "tp": float(tp),
            "deviation": self.deviation,
            "magic": self.magic,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        print(f"📤 BUY {self.symbol} @ {entry:.5f} VOL={volume} SL={sl:.5f} TP={tp:.5f}")
        result = mt5.order_send(request)
        
        if result is None:
            print(f"❌ Order failed: {mt5.last_error()}")
            return None
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Order failed: retcode={result.retcode}")
            # Try with FOK filling
            request["type_filling"] = mt5.ORDER_FILLING_FOK
            result = mt5.order_send(request)
            
            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                print("✅ Order succeeded with FOK filling")
                return result
        
        return result
    
    def open_sell_position(self, tick, sl, tp, comment="", volume=None, risk_pct=None):
        """
        Open SELL position
        
        Args:
            tick: Current tick data
            sl: Stop loss price
            tp: Take profit price
            comment: Order comment
            volume: Position volume (required)
            risk_pct: Not used in simplified version
            
        Returns:
            Order result
        """
        if volume is None:
            print("❌ Volume is required")
            return None
        
        entry = tick.bid
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_SELL,
            "price": entry,
            "sl": float(sl),
            "tp": float(tp),
            "deviation": self.deviation,
            "magic": self.magic,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        print(f"📤 SELL {self.symbol} @ {entry:.5f} VOL={volume} SL={sl:.5f} TP={tp:.5f}")
        result = mt5.order_send(request)
        
        if result is None:
            print(f"❌ Order failed: {mt5.last_error()}")
            return None
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Order failed: retcode={result.retcode}")
            # Try with FOK filling
            request["type_filling"] = mt5.ORDER_FILLING_FOK
            result = mt5.order_send(request)
            
            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                print("✅ Order succeeded with FOK filling")
                return result
        
        return result
    
    def modify_sl_tp(self, ticket, new_sl=None, new_tp=None):
        """
        Modify SL/TP of existing position
        
        Args:
            ticket: Position ticket
            new_sl: New stop loss
            new_tp: New take profit
            
        Returns:
            Modification result
        """
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "symbol": self.symbol,
        }
        
        if new_sl is not None:
            request["sl"] = float(new_sl)
        if new_tp is not None:
            request["tp"] = float(new_tp)
        
        result = mt5.order_send(request)
        return result
    
    def close_all_positions(self):
        """Close all open positions"""
        positions = mt5.positions_get(symbol=self.symbol)
        
        if positions is None or len(positions) == 0:
            return
        
        for pos in positions:
            tick = mt5.symbol_info_tick(self.symbol)
            if not tick:
                continue
            
            if pos.type == mt5.POSITION_TYPE_BUY:
                price = tick.bid
                order_type = mt5.ORDER_TYPE_SELL
            else:
                price = tick.ask
                order_type = mt5.ORDER_TYPE_BUY
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": self.symbol,
                "volume": pos.volume,
                "type": order_type,
                "position": pos.ticket,
                "price": price,
                "deviation": self.deviation,
                "magic": self.magic,
                "comment": "Close position",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            mt5.order_send(request)
