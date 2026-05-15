"""
Main application entry point.
Solana Memecoin Analyzer & Alert Generator.
"""
import asyncio
from datetime import datetime
import pandas as pd
from src.utils import db, log
from src.collectors import MockCollector
from src.analytics import StatisticsAnalyzer, PatternFinder, AntiScamAnalyzer
from src.generators import AlertFilterGenerator, Backtester
from src.models import TokenClassification


async def main():
    """Main application function."""
    log.info("Starting Solana Memecoin Analyzer...")
    
    # Initialize components
    collector = MockCollector()
    stats_analyzer = StatisticsAnalyzer()
    pattern_finder = PatternFinder()
    anti_scam = AntiScamAnalyzer()
    alert_generator = AlertFilterGenerator()
    backtester = Backtester()
    
    # Start collector
    await collector.start()
    log.info("Collector started")
    
    # Simulate collecting tokens over time
    log.info("Collecting mock token data...")
    all_tokens = []
    all_snapshots = []
    
    # Collect multiple batches of tokens
    for batch in range(10):
        new_tokens = await collector.fetch_new_tokens()
        all_tokens.extend(new_tokens)
        
        # Collect snapshots for all known tokens
        for token_data in collector.get_all_tokens():
            token_id = token_data.get('address')
            snapshot = await collector.fetch_token_snapshot(token_id)
            if snapshot:
                all_snapshots.append(snapshot)
        
        log.info(f"Batch {batch + 1}: {len(new_tokens)} new tokens, {len(all_tokens)} total")
        await asyncio.sleep(0.5)  # Simulate time passing
    
    log.info(f"Collection complete: {len(all_tokens)} tokens, {len(all_snapshots)} snapshots")
    
    # Convert to DataFrame for analysis
    if all_snapshots:
        df = pd.DataFrame(all_snapshots)
        
        # Calculate ATH multiplier for each token
        token_data_list = collector.get_all_tokens()
        token_ath_map = {t['address']: t.get('ath', 0) / t.get('initial_market_cap', 1) 
                        for t in token_data_list}
        
        df['ath_multiplier'] = df['token_id'].map(token_ath_map)
        df['is_successful'] = df['ath_multiplier'] >= 3.0
        
        log.info(f"DataFrame created with {len(df)} records")
        
        # Run statistical analysis
        log.info("Running statistical analysis...")
        feature_columns = [
            'market_cap', 'liquidity', 'makers_1m', 'fresh_wallets_percent',
            'dev_hold_percent', 'snipers_hold_percent', 'holders'
        ]
        
        stats = stats_analyzer.calculate_basic_stats(df['market_cap'].dropna().tolist())
        log.info(f"Market Cap Stats: mean=${stats['mean']:,.0f}, median=${stats['median']:,.0f}")
        
        # Find patterns in successful tokens
        log.info("Finding patterns in successful tokens...")
        ranges = pattern_finder.find_common_ranges(
            df=df,
            target_column='ath_multiplier',
            success_threshold=3.0,
            feature_columns=[c for c in feature_columns if c in df.columns]
        )
        
        for field, data in list(ranges.items())[:3]:
            if 'optimal_range' in data:
                opt = data['optimal_range']
                log.info(f"{field}: optimal range [{opt['min']:.2f}, {opt['max']:.2f}] "
                        f"(success rate: {data['success_rate']*100:.1f}%)")
        
        # Analyze distribution differences
        log.info("Analyzing distribution differences...")
        dist_diff = pattern_finder.analyze_distribution_differences(
            df=df,
            target_column='ath_multiplier',
            success_threshold=3.0,
            feature_columns=[c for c in feature_columns if c in df.columns]
        )
        
        # Run anti-scam analysis on sample
        log.info("Running anti-scam analysis...")
        sample_snapshot = all_snapshots[0] if all_snapshots else {}
        risk_analysis = anti_scam.analyze_token(sample_snapshot)
        log.info(f"Sample risk analysis: {risk_analysis['risk_level']} (score: {risk_analysis['risk_score']})")
        
        # Generate alert filters
        log.info("Generating alert filters...")
        filters = alert_generator.generate_filters(
            df=df,
            target_column='ath_multiplier',
            success_thresholds={'strong': 3.0, 'moonshot': 10.0}
        )
        
        log.info(f"Generated {len(filters)} alert filters")
        
        # Display top filters
        for i, filter_config in enumerate(filters[:3]):
            log.info(f"\n{alert_generator.format_filter_for_display(filter_config)}")
        
        # Run backtesting
        log.info("\nRunning backtesting...")
        backtest_results = backtester.compare_filters(
            df=df,
            filters=filters,
            target_column='ath_multiplier'
        )
        
        if 'best_balanced' in backtest_results:
            best = backtest_results['best_balanced']
            log.info(f"\nBest balanced filter: {best['filter_name']}")
            log.info(f"Success rate: {best['success_rate']*100:.1f}%")
            log.info(f"Signals: {best['signals']}, Successful: {best['successful_signals']}")
            log.info(f"Recommendation: {backtest_results['recommendation']}")
        
        # Save results summary
        results_summary = {
            'total_tokens': len(all_tokens),
            'total_snapshots': len(all_snapshots),
            'filters_generated': len(filters),
            'analysis_timestamp': datetime.utcnow().isoformat(),
        }
        
        log.info(f"\n=== Analysis Complete ===")
        log.info(f"Total tokens analyzed: {results_summary['total_tokens']}")
        log.info(f"Alert filters generated: {results_summary['filters_generated']}")
        log.info(f"Results saved at: {results_summary['analysis_timestamp']}")
    
    # Stop collector
    await collector.stop()
    log.info("Collector stopped")
    
    return {
        'tokens': len(all_tokens),
        'snapshots': len(all_snapshots),
        'filters': len(filters) if all_snapshots else 0
    }


if __name__ == "__main__":
    result = asyncio.run(main())
    print(f"\nFinal Result: {result}")
