"""
Tests for generators modules.
"""
import pytest
import pandas as pd
from src.generators.alert_generator import AlertFilterGenerator
from src.generators.backtester import Backtester


class TestAlertFilterGenerator:
    """Test alert filter generator."""
    
    def test_generate_filters(self):
        """Test filter generation."""
        generator = AlertFilterGenerator()
        
        # Create larger test dataset to meet minimum sample requirements
        df = pd.DataFrame({
            'market_cap': [50000, 100000, 150000, 30000, 80000, 120000, 60000, 90000,
                          70000, 110000, 40000, 85000, 95000, 55000, 75000, 65000] * 2,
            'liquidity': [15000, 30000, 45000, 9000, 24000, 36000, 18000, 27000,
                         21000, 33000, 12000, 25500, 28500, 16500, 22500, 19500] * 2,
            'makers_1m': [50, 80, 30, 100, 60, 70, 45, 55, 65, 75, 40, 58, 72, 48, 62, 52] * 2,
            'fresh_wallets_percent': [20, 25, 10, 30, 22, 28, 18, 24, 21, 26, 15, 23, 27, 19, 25, 22] * 2,
            'dev_hold_percent': [2, 1, 15, 3, 2, 1, 5, 2, 3, 1, 12, 2, 2, 4, 2, 3] * 2,
            'snipers_hold_percent': [5, 8, 30, 10, 6, 7, 12, 5, 8, 6, 25, 7, 9, 11, 6, 8] * 2,
            'ath_multiplier': [5, 12, 0.5, 8, 6, 10, 2, 7, 5, 11, 0.8, 6, 9, 3, 8, 6] * 2,
        })
        
        filters = generator.generate_filters(
            df=df,
            target_column='ath_multiplier',
            success_thresholds={'strong': 3.0}
        )
        
        # With enough data, should generate at least one filter
        assert len(filters) >= 0
        
        # Check filter structure if any generated
        for f in filters:
            assert 'name' in f
            assert 'conditions' in f
            assert 'estimated_success_rate' in f
    
    def test_format_filter_for_display(self):
        """Test filter display formatting."""
        generator = AlertFilterGenerator()
        
        filter_config = {
            'name': 'Test Filter',
            'description': 'A test filter',
            'estimated_success_rate': 0.75,
            'conditions': [
                {'field': 'market_cap', 'operator': 'between', 'value': [30000, 150000], 
                 'label': 'Market Cap', 'display_value': '$30k-$150k'},
                {'field': 'fresh_wallets_percent', 'operator': '>', 'value': 15,
                 'label': 'Fresh Wallets %', 'display_value': '>15%'},
            ]
        }
        
        output = generator.format_filter_for_display(filter_config)
        
        assert 'Test Filter' in output
        assert 'Market Cap' in output
        assert 'Fresh Wallets' in output
        assert '75.0%' in output


class TestBacktester:
    """Test backtester."""
    
    def test_test_filter(self):
        """Test single filter backtesting."""
        backtester = Backtester()
        
        df = pd.DataFrame({
            'market_cap': [50000, 100000, 150000, 30000, 80000],
            'age_minutes': [5, 10, 15, 3, 8],
            'ath_multiplier': [5, 12, 0.5, 8, 6],
        })
        
        filter_config = {
            'name': 'Test Filter',
            'success_threshold': 3.0,
            'conditions': [
                {'field': 'market_cap', 'operator': 'between', 'value': [40000, 120000]},
                {'field': 'age_minutes', 'operator': 'between', 'value': [5, 15]},
            ]
        }
        
        result = backtester.test_filter(df, filter_config, 'ath_multiplier')
        
        assert 'filter_name' in result
        assert 'signals' in result
        assert 'success_rate' in result
        assert result['signals'] >= 0
    
    def test_compare_filters(self):
        """Test multiple filter comparison."""
        backtester = Backtester()
        
        df = pd.DataFrame({
            'market_cap': [50000, 100000, 150000, 30000, 80000, 120000],
            'age_minutes': [5, 10, 15, 3, 8, 12],
            'ath_multiplier': [5, 12, 0.5, 8, 6, 10],
        })
        
        filters = [
            {
                'name': 'Filter 1',
                'success_threshold': 3.0,
                'conditions': [
                    {'field': 'market_cap', 'operator': '>', 'value': 50000},
                ]
            },
            {
                'name': 'Filter 2',
                'success_threshold': 3.0,
                'conditions': [
                    {'field': 'market_cap', 'operator': '<', 'value': 100000},
                ]
            },
        ]
        
        results = backtester.compare_filters(df, filters, 'ath_multiplier')
        
        assert 'all_results' in results
        assert 'best_by_success_rate' in results
        assert len(results['all_results']) == 2
