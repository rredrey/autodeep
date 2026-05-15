"""
Anti-scam analysis module for detecting suspicious tokens.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from config.settings import settings


class AntiScamAnalyzer:
    """Detect suspicious patterns and potential scams."""
    
    def __init__(self):
        self.suspicious_volume_ratio = settings.analytics.suspicious_volume_ratio
        self.max_sniper_hold_percent = settings.analytics.max_sniper_hold_percent
        self.max_dev_hold_percent = settings.analytics.max_dev_hold_percent
        self.min_makers_per_volume = settings.analytics.min_makers_per_volume
    
    def analyze_token(self, snapshot_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single token snapshot for scam indicators.
        
        Returns risk assessment with flags and scores.
        """
        flags = []
        risk_score = 0
        
        # Extract metrics
        volume = float(snapshot_data.get('total_volume', 0))
        makers = int(snapshot_data.get('makers_1m', 0) or snapshot_data.get('total_txs', 0))
        snipers_hold = float(snapshot_data.get('snipers_hold_percent', 0))
        dev_hold = float(snapshot_data.get('dev_hold_percent', 0))
        bundle_hold = float(snapshot_data.get('bundle_hold_percent', 0))
        bot_traders_percent = float(snapshot_data.get('bot_traders_percent', 0))
        fresh_wallets_percent = float(snapshot_data.get('fresh_wallets_percent', 0))
        buys = int(snapshot_data.get('total_buys', 0))
        sells = int(snapshot_data.get('total_sells', 0))
        
        # Check for suspicious volume (high volume, low makers = possible wash trading)
        if makers > 0:
            volume_per_maker = volume / makers
            if volume_per_maker > 10000:  # More than $10k per maker
                flags.append({
                    'type': 'suspicious_volume',
                    'severity': 'high',
                    'message': f'High volume per maker: ${volume_per_maker:.2f}',
                    'value': volume_per_maker
                })
                risk_score += 30
        
        # Check sniper concentration
        if snipers_hold > self.max_sniper_hold_percent:
            flags.append({
                'type': 'high_sniper_hold',
                'severity': 'high',
                'message': f'Snipers hold {snipers_hold:.1f}% of supply',
                'value': snipers_hold
            })
            risk_score += 25
        
        # Check dev holdings
        if dev_hold > self.max_dev_hold_percent:
            flags.append({
                'type': 'high_dev_hold',
                'severity': 'medium',
                'message': f'Dev holds {dev_hold:.1f}% of supply',
                'value': dev_hold
            })
            risk_score += 20
        
        # Check bundle holdings
        if bundle_hold > 20:
            flags.append({
                'type': 'high_bundle_hold',
                'severity': 'medium',
                'message': f'Bundles hold {bundle_hold:.1f}% of supply',
                'value': bundle_hold
            })
            risk_score += 15
        
        # Check for wash trading pattern (similar buy/sell from same entities)
        if buys > 0 and sells > 0:
            buy_sell_ratio = buys / sells
            if buy_sell_ratio > 5 or buy_sell_ratio < 0.2:
                flags.append({
                    'type': 'imbalanced_trading',
                    'severity': 'medium',
                    'message': f'Unusual buy/sell ratio: {buy_sell_ratio:.2f}',
                    'value': buy_sell_ratio
                })
                risk_score += 15
        
        # Check bot trader percentage
        if bot_traders_percent > 50:
            flags.append({
                'type': 'high_bot_activity',
                'severity': 'medium',
                'message': f'{bot_traders_percent:.1f}% bot traders',
                'value': bot_traders_percent
            })
            risk_score += 15
        
        # Check for fake fresh wallets (high fresh wallet % but low organic growth)
        if fresh_wallets_percent > 50:
            flags.append({
                'type': 'suspicious_fresh_wallets',
                'severity': 'low',
                'message': f'Unusually high fresh wallet percentage: {fresh_wallets_percent:.1f}%',
                'value': fresh_wallets_percent
            })
            risk_score += 10
        
        # Determine overall risk level
        if risk_score >= 60:
            risk_level = 'critical'
        elif risk_score >= 40:
            risk_level = 'high'
        elif risk_score >= 25:
            risk_level = 'medium'
        elif risk_score >= 10:
            risk_level = 'low'
        else:
            risk_level = 'safe'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'flags': flags,
            'is_suspicious': risk_score >= 40,
            'recommendation': 'avoid' if risk_score >= 40 else 'caution' if risk_score >= 25 else 'ok'
        }
    
    def batch_analyze(
        self, 
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Analyze multiple tokens and add risk columns to DataFrame.
        """
        results = []
        
        for idx, row in df.iterrows():
            analysis = self.analyze_token(row.to_dict())
            results.append({
                'risk_score': analysis['risk_score'],
                'risk_level': analysis['risk_level'],
                'is_suspicious': analysis['is_suspicious'],
                'flag_count': len(analysis['flags']),
            })
        
        df_result = df.copy()
        for key in results[0].keys():
            df_result[key] = [r[key] for r in results]
        
        return df_result
    
    def detect_wash_trading(self, snapshots: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Detect potential wash trading patterns in snapshot history.
        """
        if len(snapshots) < 3:
            return {'is_wash_trading': False, 'confidence': 0, 'patterns': []}
        
        patterns = []
        
        # Check for regular volume patterns (bot-like behavior)
        volumes = [float(s.get('volume_1m', 0)) for s in snapshots]
        if len(volumes) >= 5:
            # Calculate volume consistency (wash trading often has very consistent volumes)
            volume_std = np.std(volumes)
            volume_mean = np.mean(volumes)
            
            if volume_mean > 0:
                cv = volume_std / volume_mean  # Coefficient of variation
                
                if cv < 0.2:  # Very consistent volumes
                    patterns.append({
                        'type': 'consistent_volume',
                        'description': 'Unusually consistent trading volume',
                        'cv': cv
                    })
        
        # Check for circular trading (similar buy/sell amounts)
        for snapshot in snapshots:
            buy_vol = float(snapshot.get('buy_volume_1m', 0))
            sell_vol = float(snapshot.get('sell_volume_1m', 0))
            
            if buy_vol > 0 and sell_vol > 0:
                ratio = min(buy_vol, sell_vol) / max(buy_vol, sell_vol)
                if ratio > 0.95:  # Nearly equal buy/sell
                    patterns.append({
                        'type': 'circular_trading',
                        'description': 'Nearly equal buy/sell volumes',
                        'ratio': ratio
                    })
        
        is_wash_trading = len(patterns) >= 2
        confidence = len(patterns) / 5  # Normalize to 0-1
        
        return {
            'is_wash_trading': is_wash_trading,
            'confidence': min(confidence, 1.0),
            'patterns': patterns
        }
