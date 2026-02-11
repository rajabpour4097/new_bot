"""
Position Manager Module
Manages open positions and interacts with MT5
"""

import MetaTrader5 as mt5


class PositionManager:
    """Manages trading positions"""
    
    def __init__(self, symbol, max_positions=1, move_to_be_at_r=1.0,
                 partial_close_enabled=False, partial_close_at_r=1.5,
                 partial_close_pct=50, pip_size=0.0001):
        """
        Initialize PositionManager
        
        Args:
            symbol: Trading symbol
            max_positions: Maximum concurrent positions
            move_to_be_at_r: Move SL to breakeven at this R multiple
            partial_close_enabled: Enable partial position close
            partial_close_at_r: Partial close at this R multiple
            partial_close_pct: Percentage to close partially
            pip_size: Size of one pip
        """
        self.symbol = symbol
        self.max_positions = max_positions
        self.move_to_be_at_r = move_to_be_at_r
        self.partial_close_enabled = partial_close_enabled
        self.partial_close_at_r = partial_close_at_r
        self.partial_close_pct = partial_close_pct
        self.pip_size = pip_size
        
        # Track position state
        self.managed_positions = {}  # ticket: {entry, sl, tp, direction, r_value, ...}
        
    def get_open_positions(self):
        """
        Get currently open positions
        
        Returns:
            list: List of open positions
        """
        positions = mt5.positions_get(symbol=self.symbol)
        return positions if positions else []
    
    def can_open_position(self):
        """
        Check if new position can be opened
        
        Returns:
            bool: True if can open position
        """
        open_positions = self.get_open_positions()
        return len(open_positions) < self.max_positions
    
    def open_position(self, direction, entry_price, sl_price, tp_price,
                     volume, magic_number, comment="", mt5_connector=None):
        """
        Open a new position
        
        Args:
            direction: 'BUY' or 'SELL'
            entry_price: Entry price
            sl_price: Stop loss price
            tp_price: Take profit price
            volume: Position volume
            magic_number: Magic number
            comment: Order comment
            mt5_connector: MT5Connector instance
            
        Returns:
            dict: Result with ticket or error
        """
        if not self.can_open_position():
            return {
                'success': False,
                'reason': f'Max positions limit reached: {self.max_positions}'
            }
        
        # Get current tick
        tick = mt5.symbol_info_tick(self.symbol)
        if not tick:
            return {
                'success': False,
                'reason': 'Failed to get tick data'
            }
        
        # Send order via MT5Connector
        if mt5_connector is None:
            return {
                'success': False,
                'reason': 'MT5Connector not provided'
            }
        
        try:
            if direction == 'BUY':
                result = mt5_connector.open_buy_position(
                    tick=tick,
                    sl=sl_price,
                    tp=tp_price,
                    comment=comment,
                    volume=volume
                )
            elif direction == 'SELL':
                result = mt5_connector.open_sell_position(
                    tick=tick,
                    sl=sl_price,
                    tp=tp_price,
                    comment=comment,
                    volume=volume
                )
            else:
                return {
                    'success': False,
                    'reason': f'Invalid direction: {direction}'
                }
            
            if result and hasattr(result, 'order'):
                ticket = result.order
                
                # Track position
                r_value = abs(entry_price - sl_price)
                
                self.managed_positions[ticket] = {
                    'entry': entry_price,
                    'sl': sl_price,
                    'tp': tp_price,
                    'direction': direction,
                    'r_value': r_value,
                    'be_moved': False,
                    'partial_closed': False,
                    'volume': volume
                }
                
                return {
                    'success': True,
                    'ticket': ticket,
                    'entry': entry_price,
                    'sl': sl_price,
                    'tp': tp_price
                }
            
            return {
                'success': False,
                'reason': 'Order failed',
                'result': result
            }
            
        except Exception as e:
            return {
                'success': False,
                'reason': f'Exception: {str(e)}'
            }
    
    def update_position_management(self, mt5_connector=None):
        """
        Update position management (move to BE, partial close)
        
        Args:
            mt5_connector: MT5Connector instance
            
        Returns:
            list: List of management actions taken
        """
        actions = []
        
        open_positions = self.get_open_positions()
        
        for pos in open_positions:
            ticket = pos.ticket
            
            if ticket not in self.managed_positions:
                continue
            
            pos_info = self.managed_positions[ticket]
            entry = pos_info['entry']
            sl = pos_info['sl']
            direction = pos_info['direction']
            r_value = pos_info['r_value']
            
            current_price = pos.price_current
            
            # Calculate current profit in R
            if direction == 'BUY':
                profit_r = (current_price - entry) / r_value
            else:
                profit_r = (entry - current_price) / r_value
            
            # Move to breakeven
            if profit_r >= self.move_to_be_at_r and not pos_info['be_moved']:
                if mt5_connector:
                    result = mt5_connector.modify_sl_tp(ticket, new_sl=entry)
                    if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                        pos_info['be_moved'] = True
                        pos_info['sl'] = entry
                        actions.append({
                            'ticket': ticket,
                            'action': 'moved_to_be',
                            'new_sl': entry
                        })
            
            # Partial close
            if (self.partial_close_enabled and 
                profit_r >= self.partial_close_at_r and 
                not pos_info['partial_closed']):
                
                partial_volume = pos.volume * (self.partial_close_pct / 100)
                
                # Note: MT5 partial close requires specific logic
                # This is simplified - actual implementation may need adjustment
                pos_info['partial_closed'] = True
                actions.append({
                    'ticket': ticket,
                    'action': 'partial_close_attempted',
                    'volume': partial_volume
                })
        
        return actions
    
    def close_all_positions(self, mt5_connector=None):
        """
        Close all open positions
        
        Args:
            mt5_connector: MT5Connector instance
            
        Returns:
            int: Number of positions closed
        """
        if mt5_connector:
            mt5_connector.close_all_positions()
        
        closed_count = len(self.managed_positions)
        self.managed_positions.clear()
        
        return closed_count
    
    def remove_closed_positions(self):
        """
        Remove positions that are no longer open from tracking
        """
        open_tickets = {pos.ticket for pos in self.get_open_positions()}
        
        closed_tickets = [
            ticket for ticket in self.managed_positions.keys()
            if ticket not in open_tickets
        ]
        
        for ticket in closed_tickets:
            del self.managed_positions[ticket]
