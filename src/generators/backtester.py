"""
Backtesting module for testing alert filters on historical data.
"""
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime


class Backtester:
    """Test alert filters against historical token data."""
    
    def __init__(self):
        pass
    
    def test_filter(
        self,
        df: pd.DataFrame,
        filter_config: Dict[str, Any],
        target_column: str = 'ath_multiplier'
    ) -> Dict[str, Any]:
        """
        Test a single filter against historical data.
        
        Args:
            df: Historical token data
            filter_config: Filter configuration
            target_column: Column to measure success
        
        Returns:
            Backtest results
        """
        df_filtered = self._apply_filter(df, filter_config)
        
        total_tokens = len(df)
        signal_tokens = len(df_filtered)
        
        if signal_tokens == 0:
            return {
                'filter_name': filter_config['name'],
                'total_tokens': total_tokens,
                'signals': 0,
                'successful_signals': 0,
                'success_rate': 0.0,
                'false_positives': 0,
                'missed_opportunities': 0,
                'metrics': {}
            }
        
        threshold = filter_config.get('success_threshold', 3.0)
        successful = (df_filtered[target_column] >= threshold).sum()
        
        # Calculate missed opportunities (successful tokens not caught by filter)
        all_successful = df[df[target_column] >= threshold]
        missed = len(all_successful) - successful
        
        success_rate = successful / signal_tokens if signal_tokens > 0 else 0
        
        return {
            'filter_name': filter_config['name'],
            'total_tokens': total_tokens,
            'signals': signal_tokens,
            'successful_signals': int(successful),
            'failed_signals': signal_tokens - int(successful),
            'success_rate': success_rate,
            'false_positives': signal_tokens - int(successful),
            'missed_opportunities': int(missed),
            'precision': success_rate,
            'recall': successful / len(all_successful) if len(all_successful) > 0 else 0,
            'estimated_success_rate': filter_config.get('estimated_success_rate', 0),
        }
    
    def test_multiple_filters(
        self,
        df: pd.DataFrame,
        filters: List[Dict[str, Any]],
        target_column: str = 'ath_multiplier'
    ) -> List[Dict[str, Any]]:
        """Test multiple filters and return comparative results."""
        results = []
        
        for filter_config in filters:
            result = self.test_filter(df, filter_config, target_column)
            results.append(result)
        
        # Sort by success rate
        results.sort(key=lambda x: (x['success_rate'], x['signals']), reverse=True)
        
        return results
    
    def compare_filters(
        self,
        df: pd.DataFrame,
        filters: List[Dict[str, Any]],
        target_column: str = 'ath_multiplier'
    ) -> Dict[str, Any]:
        """Compare multiple filters and provide recommendations."""
        results = self.test_multiple_filters(df, filters, target_column)
        
        if not results:
            return {'error': 'No filters to compare'}
        
        # Find best by different criteria
        best_by_success_rate = max(results, key=lambda x: x['success_rate'])
        best_by_signals = max(results, key=lambda x: x['signals'])
        best_balanced = max(
            results, 
            key=lambda x: x['success_rate'] * 0.7 + (x['signals'] / max(1, max(r['signals'] for r in results))) * 0.3
        )
        
        return {
            'all_results': results,
            'best_by_success_rate': best_by_success_rate,
            'best_by_volume': best_by_signals,
            'best_balanced': best_balanced,
            'recommendation': self._generate_recommendation(best_balanced, results),
        }
    
    def _apply_filter(
        self,
        df: pd.DataFrame,
        filter_config: Dict[str, Any]
    ) -> pd.DataFrame:
        """Apply filter conditions to DataFrame."""
        df_filtered = df.copy()
        
        for cond in filter_config.get('conditions', []):
            field = cond['field']
            op = cond['operator']
            value = cond['value']
            
            if field not in df_filtered.columns:
                continue
            
            if op == 'between':
                mask = (df_filtered[field] >= value[0]) & (df_filtered[field] <= value[1])
            elif op == '>':
                mask = df_filtered[field] > value
            elif op == '>=':
                mask = df_filtered[field] >= value
            elif op == '<':
                mask = df_filtered[field] < value
            elif op == '<=':
                mask = df_filtered[field] <= value
            elif op == '==':
                mask = df_filtered[field] == value
            else:
                continue
            
            df_filtered = df_filtered[mask]
        
        return df_filtered
    
    def _generate_recommendation(
        self,
        best_filter: Dict[str, Any],
        all_results: List[Dict[str, Any]]
    ) -> str:
        """Generate recommendation based on backtest results."""
        success_rate = best_filter['success_rate']
        signals = best_filter['signals']
        
        if success_rate >= 0.8:
            rec = "Excellent filter with very high success rate."
        elif success_rate >= 0.6:
            rec = "Good filter with solid success rate."
        elif success_rate >= 0.4:
            rec = "Moderate filter, consider combining with other filters."
        else:
            rec = "Low success rate, recommend refinement or removal."
        
        if signals < 5:
            rec += " Note: Low signal volume may indicate overfitting."
        elif signals > 100:
            rec += " High signal volume provides good opportunity coverage."
        
        return rec
    
    def run_time_series_backtest(
        self,
        df: pd.DataFrame,
        filter_config: Dict[str, Any],
        time_column: str = 'timestamp'
    ) -> List[Dict[str, Any]]:
        """
        Run backtest in time-series fashion (simulate real-time performance).
        """
        df_sorted = df.sort_values(time_column)
        
        # Split into time periods (e.g., weekly)
        if time_column in df_sorted.columns:
            df_sorted[time_column] = pd.to_datetime(df_sorted[time_column])
            df_sorted['week'] = df_sorted[time_column].dt.isocalendar().week
            
            results = []
            for week in df_sorted['week'].unique():
                # Use previous weeks for training, current week for testing
                train_mask = df_sorted['week'] < week
                test_mask = df_sorted['week'] == week
                
                if train_mask.sum() == 0 or test_mask.sum() == 0:
                    continue
                
                train_df = df_sorted[train_mask]
                test_df = df_sorted[test_mask]
                
                result = self.test_filter(test_df, filter_config)
                result['period'] = f'Week {week}'
                result['training_samples'] = len(train_df)
                results.append(result)
            
            return results
        
        return []
