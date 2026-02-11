"""
Risk Manager Module
Manages risk, calculates SL/TP levels
"""


class RiskManager:
    """Manages trade risk and calculates stops"""
    
    def __init__(self, min_sl_pips=3.0, max_sl_pips=25.0, sl_buffer_pips=2.0,
                 min_rr=1.5, risk_pct=0.01, pip_size=0.0001):
        """
        Initialize RiskManager
        
        Args:
            min_sl_pips: Minimum stop loss in pips
            max_sl_pips: Maximum stop loss in pips
            sl_buffer_pips: Buffer beyond pullback extreme
            min_rr: Minimum risk/reward ratio
            risk_pct: Risk percentage per trade
            pip_size: Size of one pip
        """
        self.min_sl_pips = min_sl_pips
        self.max_sl_pips = max_sl_pips
        self.sl_buffer_pips = sl_buffer_pips
        self.min_rr = min_rr
        self.risk_pct = risk_pct
        self.pip_size = pip_size
        
    def calculate_stop_loss(self, signal_info, entry_price):
        """
        Calculate structural stop loss
        
        Args:
            signal_info: Signal information with pullback data
            entry_price: Entry price
            
        Returns:
            dict: SL info or None if invalid
        """
        direction = signal_info['direction']
        pullback = signal_info['pullback_info']
        
        if direction == 'BUY':
            # SL below pullback low + buffer
            pullback_low = pullback['pullback_low']
            sl_price = pullback_low - (self.sl_buffer_pips * self.pip_size)
            
            sl_distance_pips = (entry_price - sl_price) / self.pip_size
            
        elif direction == 'SELL':
            # SL above pullback high + buffer
            pullback_high = pullback['pullback_high']
            sl_price = pullback_high + (self.sl_buffer_pips * self.pip_size)
            
            sl_distance_pips = (sl_price - entry_price) / self.pip_size
            
        else:
            return None
        
        # Validate SL size
        if sl_distance_pips < self.min_sl_pips:
            return {
                'valid': False,
                'reason': f'SL too small: {sl_distance_pips:.1f} pips < min {self.min_sl_pips}'
            }
        
        if sl_distance_pips > self.max_sl_pips:
            return {
                'valid': False,
                'reason': f'SL too large: {sl_distance_pips:.1f} pips > max {self.max_sl_pips}'
            }
        
        return {
            'valid': True,
            'sl_price': sl_price,
            'sl_pips': sl_distance_pips,
            'risk_amount_per_lot': sl_distance_pips * self.pip_size
        }
    
    def find_next_structure_level(self, m15_data, entry_price, direction):
        """
        Find next major structure level for TP
        
        Args:
            m15_data: DataFrame with M15 data
            entry_price: Entry price
            direction: 'BUY' or 'SELL'
            
        Returns:
            float: Target price level or None
        """
        lookback = min(100, len(m15_data))
        recent_data = m15_data.tail(lookback)
        
        if direction == 'BUY':
            # Find next resistance (swing high) above entry
            highs = recent_data['high'].values
            potential_targets = [h for h in highs if h > entry_price]
            
            if potential_targets:
                # Use nearest significant high
                return max(potential_targets)
        
        elif direction == 'SELL':
            # Find next support (swing low) below entry
            lows = recent_data['low'].values
            potential_targets = [l for l in lows if l < entry_price]
            
            if potential_targets:
                # Use nearest significant low
                return min(potential_targets)
        
        return None
    
    def calculate_take_profit(self, signal_info, entry_price, sl_info, m15_data):
        """
        Calculate take profit level
        
        Args:
            signal_info: Signal information
            entry_price: Entry price
            sl_info: Stop loss information
            m15_data: M15 data for structure levels
            
        Returns:
            dict: TP info or None if invalid
        """
        if not sl_info.get('valid'):
            return None
        
        direction = signal_info['direction']
        sl_pips = sl_info['sl_pips']
        
        # Try to find structural TP
        structure_tp = self.find_next_structure_level(m15_data, entry_price, direction)
        
        if structure_tp is not None:
            if direction == 'BUY':
                tp_distance_pips = (structure_tp - entry_price) / self.pip_size
            else:
                tp_distance_pips = (entry_price - structure_tp) / self.pip_size
            
            # Calculate RR
            rr_ratio = tp_distance_pips / sl_pips
            
            if rr_ratio >= self.min_rr:
                return {
                    'valid': True,
                    'tp_price': structure_tp,
                    'tp_pips': tp_distance_pips,
                    'rr_ratio': rr_ratio,
                    'type': 'structural'
                }
        
        # Fallback: Use minimum RR
        min_tp_pips = sl_pips * self.min_rr
        
        if direction == 'BUY':
            tp_price = entry_price + (min_tp_pips * self.pip_size)
        else:
            tp_price = entry_price - (min_tp_pips * self.pip_size)
        
        return {
            'valid': True,
            'tp_price': tp_price,
            'tp_pips': min_tp_pips,
            'rr_ratio': self.min_rr,
            'type': 'minimum_rr'
        }
    
    def validate_trade(self, signal_info, entry_price, sl_info, tp_info):
        """
        Final validation of trade setup
        
        Args:
            signal_info: Signal information
            entry_price: Entry price
            sl_info: SL information
            tp_info: TP information
            
        Returns:
            dict: Validation result
        """
        if not sl_info.get('valid'):
            return {
                'valid': False,
                'reason': sl_info.get('reason', 'Invalid SL')
            }
        
        if not tp_info.get('valid'):
            return {
                'valid': False,
                'reason': 'Invalid TP'
            }
        
        rr_ratio = tp_info['rr_ratio']
        
        if rr_ratio < self.min_rr:
            return {
                'valid': False,
                'reason': f'RR too low: {rr_ratio:.2f} < {self.min_rr}'
            }
        
        return {
            'valid': True,
            'entry': entry_price,
            'sl': sl_info['sl_price'],
            'tp': tp_info['tp_price'],
            'sl_pips': sl_info['sl_pips'],
            'tp_pips': tp_info['tp_pips'],
            'rr_ratio': rr_ratio,
            'direction': signal_info['direction']
        }
