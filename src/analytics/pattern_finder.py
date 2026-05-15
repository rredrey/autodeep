"""
Pattern finder module for identifying common characteristics in successful tokens.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
from config.settings import settings


class PatternFinder:
    """Find patterns and common ranges in successful tokens."""
    
    def __init__(self):
        self.min_success_rate = settings.alert_generator.min_success_rate
        self.min_sample_size = settings.alert_generator.min_sample_size
    
    def find_common_ranges(
        self,
        df: pd.DataFrame,
        target_column: str,
        success_threshold: float,
        feature_columns: List[str],
        n_bins: int = 10
    ) -> Dict[str, Dict[str, Any]]:
        """
        Find common value ranges for features in successful tokens.
        
        Args:
            df: DataFrame with token data
            target_column: Column indicating success (e.g., 'ath_multiplier')
            success_threshold: Minimum value to be considered successful
            feature_columns: Features to analyze
            n_bins: Number of bins for discretization
        
        Returns:
            Dictionary with optimal ranges for each feature
        """
        results = {}
        
        # Mark successful tokens
        df = df.copy()
        df['is_successful'] = df[target_column] >= success_threshold
        
        for col in feature_columns:
            if col not in df.columns:
                continue
            
            # Discretize the column
            values = df[col].dropna()
            if len(values) < self.min_sample_size:
                continue
            
            # Create bins
            bins = pd.qcut(values, q=n_bins, duplicates='drop', labels=False)
            df_temp = df[[col, 'is_successful']].copy()
            df_temp['bin'] = bins
            
            # Calculate success rate per bin
            bin_stats = []
            for bin_idx in df_temp['bin'].unique():
                bin_data = df_temp[df_temp['bin'] == bin_idx]
                total = len(bin_data)
                successful = bin_data['is_successful'].sum()
                
                if total >= self.min_sample_size:
                    success_rate = successful / total
                    original_values = values[bins == bin_idx]
                    
                    bin_stats.append({
                        'bin': int(bin_idx),
                        'total': total,
                        'successful': int(successful),
                        'success_rate': success_rate,
                        'min_val': float(original_values.min()),
                        'max_val': float(original_values.max()),
                        'mean_val': float(original_values.mean()),
                    })
            
            # Find best performing bins
            if bin_stats:
                bin_stats.sort(key=lambda x: x['success_rate'], reverse=True)
                
                # Find contiguous high-performing range
                best_bins = [b for b in bin_stats if b['success_rate'] >= self.min_success_rate]
                
                if best_bins:
                    results[col] = {
                        'optimal_range': {
                            'min': min(b['min_val'] for b in best_bins),
                            'max': max(b['max_val'] for b in best_bins),
                        },
                        'success_rate': np.mean([b['success_rate'] for b in best_bins]),
                        'sample_size': sum(b['total'] for b in best_bins),
                        'all_bins': bin_stats
                    }
        
        return results
    
    def find_feature_combinations(
        self,
        df: pd.DataFrame,
        target_column: str,
        success_threshold: float,
        feature_conditions: List[Dict[str, Any]],
        min_support: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find combinations of conditions that lead to success.
        
        Args:
            df: DataFrame with token data
            target_column: Column indicating success
            success_threshold: Minimum value for success
            feature_conditions: List of conditions like {'column': 'fresh_wallets_percent', 'op': '>', 'value': 15}
            min_support: Minimum number of tokens matching combination
        
        Returns:
            List of successful condition combinations
        """
        df = df.copy()
        df['is_successful'] = df[target_column] >= success_threshold
        
        # Apply each condition and create boolean columns
        for i, cond in enumerate(feature_conditions):
            col = cond['column']
            op = cond['op']
            val = cond['value']
            
            if op == '>':
                df[f'cond_{i}'] = df[col] > val
            elif op == '<':
                df[f'cond_{i}'] = df[col] < val
            elif op == '>=':
                df[f'cond_{i}'] = df[col] >= val
            elif op == '<=':
                df[f'cond_{i}'] = df[col] <= val
            elif op == '==':
                df[f'cond_{i}'] = df[col] == val
            elif op == 'between':
                df[f'cond_{i}'] = (df[col] >= val[0]) & (df[col] <= val[1])
        
        # Find combinations
        from itertools import combinations
        
        successful_combinations = []
        cond_cols = [f'cond_{i}' for i in range(len(feature_conditions))]
        
        for r in range(1, min(4, len(cond_cols) + 1)):  # Up to 3 conditions
            for combo in combinations(cond_cols, r):
                mask = df[list(combo)].all(axis=1)
                matching = df[mask]
                
                if len(matching) >= min_support:
                    success_count = matching['is_successful'].sum()
                    success_rate = success_count / len(matching)
                    
                    if success_rate >= self.min_success_rate:
                        successful_combinations.append({
                            'conditions': [feature_conditions[int(c.split('_')[1])] for c in combo],
                            'matching_tokens': len(matching),
                            'successful_tokens': int(success_count),
                            'success_rate': success_rate,
                        })
        
        # Sort by success rate and sample size
        successful_combinations.sort(
            key=lambda x: (x['success_rate'], x['matching_tokens']), 
            reverse=True
        )
        
        return successful_combinations
    
    def analyze_distribution_differences(
        self,
        df: pd.DataFrame,
        target_column: str,
        success_threshold: float,
        feature_columns: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Analyze how feature distributions differ between successful and unsuccessful tokens.
        """
        df = df.copy()
        df['is_successful'] = df[target_column] >= success_threshold
        
        results = {}
        
        for col in feature_columns:
            if col not in df.columns:
                continue
            
            successful = df[df['is_successful'] == True][col].dropna()
            unsuccessful = df[df['is_successful'] == False][col].dropna()
            
            if len(successful) < self.min_sample_size or len(unsuccessful) < self.min_sample_size:
                continue
            
            results[col] = {
                'successful': {
                    'mean': float(successful.mean()),
                    'median': float(successful.median()),
                    'std': float(successful.std()),
                    'min': float(successful.min()),
                    'max': float(successful.max()),
                    'count': len(successful),
                },
                'unsuccessful': {
                    'mean': float(unsuccessful.mean()),
                    'median': float(unsuccessful.median()),
                    'std': float(unsuccessful.std()),
                    'min': float(unsuccessful.min()),
                    'max': float(unsuccessful.max()),
                    'count': len(unsuccessful),
                },
                'difference': float(successful.mean() - unsuccessful.mean()),
                'ratio': float(successful.mean() / unsuccessful.mean()) if unsuccessful.mean() != 0 else None,
            }
        
        return results
