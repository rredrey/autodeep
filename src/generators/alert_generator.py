"""
Alert filter generator module.
Generates optimal alert configurations based on historical data analysis.
"""
import json
from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime
from config.settings import settings
from src.analytics.pattern_finder import PatternFinder
from src.analytics.statistics import StatisticsAnalyzer


class AlertFilterGenerator:
    """Generate alert filters based on successful token patterns."""
    
    def __init__(self):
        self.pattern_finder = PatternFinder()
        self.stats_analyzer = StatisticsAnalyzer()
        self.min_success_rate = settings.alert_generator.min_success_rate
    
    def generate_filters(
        self,
        df: pd.DataFrame,
        target_column: str = 'ath_multiplier',
        success_thresholds: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate alert filters based on successful token analysis.
        
        Args:
            df: DataFrame with historical token data
            target_column: Column to measure success
            success_thresholds: Dict mapping classification to threshold
        
        Returns:
            List of generated alert filters
        """
        if success_thresholds is None:
            success_thresholds = {
                'strong': 3.0,  # x3+
                'moonshot': 10.0  # x10+
            }
        
        filters = []
        
        # Key features for early detection
        feature_columns = [
            'market_cap',
            'liquidity',
            'makers_1m',
            'fresh_wallets_percent',
            'dev_hold_percent',
            'snipers_hold_percent',
            'buy_volume_1m',
            'sell_volume_1m',
            'holders',
            'top_10_hold_percent',
            'bot_traders_percent',
        ]
        
        # Filter to only columns that exist
        available_features = [f for f in feature_columns if f in df.columns]
        
        # Generate filters for each success level
        for filter_name, threshold in success_thresholds.items():
            # Find common ranges for successful tokens
            ranges = self.pattern_finder.find_common_ranges(
                df=df,
                target_column=target_column,
                success_threshold=threshold,
                feature_columns=available_features
            )
            
            if ranges:
                # Build filter conditions
                conditions = self._build_conditions(ranges, filter_name)
                
                if conditions:
                    filters.append({
                        'name': f"Early {filter_name.title()} Pattern",
                        'description': f"Detects potential {filter_name} tokens based on early metrics",
                        'target_classification': filter_name,
                        'success_threshold': threshold,
                        'conditions': conditions,
                        'created_at': datetime.utcnow().isoformat(),
                        'metrics_used': list(ranges.keys()),
                        'estimated_success_rate': self._estimate_success_rate(df, conditions, target_column, threshold),
                    })
        
        # Generate combination-based filters
        combo_filters = self._generate_combination_filters(df, target_column, available_features)
        filters.extend(combo_filters)
        
        return filters
    
    def _build_conditions(
        self, 
        ranges: Dict[str, Dict], 
        filter_type: str
    ) -> List[Dict[str, Any]]:
        """Build filter conditions from analyzed ranges."""
        conditions = []
        
        # Age constraint (always include for early detection)
        conditions.append({
            'field': 'age_minutes',
            'operator': 'between',
            'value': [2, 30],
            'label': 'Age',
            'display_value': '2-30 min'
        })
        
        for field, data in ranges.items():
            if 'optimal_range' not in data:
                continue
            
            opt_range = data['optimal_range']
            min_val = opt_range['min']
            max_val = opt_range['max']
            
            # Format based on field type
            if field == 'market_cap':
                conditions.append({
                    'field': field,
                    'operator': 'between',
                    'value': [round(min_val, 0), round(max_val, 0)],
                    'label': 'Market Cap',
                    'display_value': f"${int(min_val/1000)}k-${int(max_val/1000)}k"
                })
            elif field == 'liquidity':
                conditions.append({
                    'field': field,
                    'operator': 'between',
                    'value': [round(min_val, 0), round(max_val, 0)],
                    'label': 'Liquidity',
                    'display_value': f"${int(min_val/1000)}k-${int(max_val/1000)}k"
                })
            elif field.endswith('_percent'):
                conditions.append({
                    'field': field,
                    'operator': 'between',
                    'value': [round(min_val, 1), round(max_val, 1)],
                    'label': field.replace('_', ' ').title(),
                    'display_value': f"{round(min_val, 1)}-{round(max_val, 1)}%"
                })
            elif 'makers' in field or 'holders' in field or 'buys' in field or 'sells' in field:
                conditions.append({
                    'field': field,
                    'operator': '>=',
                    'value': round(min_val, 0),
                    'label': field.replace('_', ' ').title(),
                    'display_value': f">={int(min_val)}"
                })
            else:
                conditions.append({
                    'field': field,
                    'operator': 'between',
                    'value': [round(min_val, 2), round(max_val, 2)],
                    'label': field.replace('_', ' ').title(),
                    'display_value': f"{round(min_val, 2)}-{round(max_val, 2)}"
                })
        
        return conditions
    
    def _generate_combination_filters(
        self,
        df: pd.DataFrame,
        target_column: str,
        feature_columns: List[str]
    ) -> List[Dict[str, Any]]:
        """Generate filters based on feature combinations."""
        filters = []
        
        # Define common condition templates
        condition_templates = []
        
        # Market cap ranges
        if 'market_cap' in feature_columns:
            condition_templates.extend([
                {'column': 'market_cap', 'op': 'between', 'value': [30000, 150000]},
                {'column': 'market_cap', 'op': 'between', 'value': [50000, 200000]},
            ])
        
        # Fresh wallets
        if 'fresh_wallets_percent' in feature_columns:
            condition_templates.extend([
                {'column': 'fresh_wallets_percent', 'op': '>', 'value': 15},
                {'column': 'fresh_wallets_percent', 'op': 'between', 'value': [15, 35]},
            ])
        
        # Dev hold
        if 'dev_hold_percent' in feature_columns:
            condition_templates.append({'column': 'dev_hold_percent', 'op': '<', 'value': 3})
        
        # Snipers hold
        if 'snipers_hold_percent' in feature_columns:
            condition_templates.append({'column': 'snipers_hold_percent', 'op': '<', 'value': 10})
        
        # Makers
        if 'makers_1m' in feature_columns:
            condition_templates.append({'column': 'makers_1m', 'op': '>', 'value': 40})
        
        # Buy/Sell ratio - calculate it first if columns exist
        if 'buy_volume_1m' in df.columns and 'sell_volume_1m' in df.columns:
            df = df.copy()
            df['buy_sell_ratio'] = df['buy_volume_1m'] / (df['sell_volume_1m'] + 1)
            condition_templates.append({'column': 'buy_sell_ratio', 'op': 'between', 'value': [1.5, 3]})
        
        # Find successful combinations
        combinations = self.pattern_finder.find_feature_combinations(
            df=df,
            target_column=target_column,
            success_threshold=3.0,
            feature_conditions=condition_templates,
            min_support=5
        )
        
        # Take top combinations
        for i, combo in enumerate(combinations[:5]):  # Top 5
            conditions = []
            for cond in combo['conditions']:
                col = cond['column']
                if col == 'buy_sell_ratio':
                    continue  # Skip calculated fields
                
                field_info = {
                    'field': col,
                    'operator': cond['op'],
                    'value': cond['value'],
                }
                
                # Add label
                if cond['op'] == 'between':
                    field_info['display_value'] = f"{cond['value'][0]}-{cond['value'][1]}"
                elif cond['op'] in ['>', '>=']:
                    field_info['display_value'] = f">{cond['value']}"
                else:
                    field_info['display_value'] = f"<{cond['value']}"
                
                field_info['label'] = col.replace('_', ' ').title()
                conditions.append(field_info)
            
            if len(conditions) >= 3:  # Only include filters with 3+ conditions
                filters.append({
                    'name': f"Combo Pattern #{i+1}",
                    'description': f"Combination filter with {len(conditions)} conditions",
                    'target_classification': 'strong',
                    'conditions': conditions,
                    'created_at': datetime.utcnow().isoformat(),
                    'matching_tokens': combo['matching_tokens'],
                    'successful_tokens': combo['successful_tokens'],
                    'estimated_success_rate': combo['success_rate'],
                })
        
        return filters
    
    def _estimate_success_rate(
        self,
        df: pd.DataFrame,
        conditions: List[Dict],
        target_column: str,
        success_threshold: float
    ) -> float:
        """Estimate success rate for a set of conditions."""
        df_filtered = df.copy()
        
        for cond in conditions:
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
            else:
                continue
            
            df_filtered = df_filtered[mask]
        
        if len(df_filtered) == 0:
            return 0.0
        
        successful = (df_filtered[target_column] >= success_threshold).sum()
        return float(successful / len(df_filtered))
    
    def export_filter(self, filter_config: Dict[str, Any]) -> str:
        """Export filter configuration as JSON string."""
        return json.dumps(filter_config, indent=2, default=str)
    
    def format_filter_for_display(self, filter_config: Dict[str, Any]) -> str:
        """Format filter for human-readable display."""
        lines = [
            f"## Alert: {filter_config['name']}",
            f"",
            f"{filter_config.get('description', '')}",
            f"",
            f"**Estimated Success Rate:** {filter_config.get('estimated_success_rate', 0)*100:.1f}%",
            f"",
            f"**Conditions:**",
        ]
        
        for cond in filter_config.get('conditions', []):
            label = cond.get('label', cond['field'])
            display = cond.get('display_value', str(cond['value']))
            lines.append(f"- {label}: {display}")
        
        return "\n".join(lines)
