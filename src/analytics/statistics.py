"""
Statistical analysis module.
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from scipy import stats


class StatisticsAnalyzer:
    """Perform statistical analysis on token data."""
    
    def __init__(self):
        pass
    
    def calculate_basic_stats(self, values: List[float]) -> Dict[str, float]:
        """Calculate basic statistics for a list of values."""
        if not values or len(values) < 2:
            return {
                "count": len(values) if values else 0,
                "min": None,
                "max": None,
                "mean": None,
                "median": None,
                "std": None,
                "variance": None,
                "q1": None,
                "q3": None,
                "p5": None,
                "p95": None,
            }
        
        arr = np.array(values)
        return {
            "count": len(values),
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "mean": float(np.mean(arr)),
            "median": float(np.median(arr)),
            "std": float(np.std(arr)),
            "variance": float(np.var(arr)),
            "q1": float(np.percentile(arr, 25)),
            "q3": float(np.percentile(arr, 75)),
            "p5": float(np.percentile(arr, 5)),
            "p95": float(np.percentile(arr, 95)),
        }
    
    def calculate_correlation_matrix(
        self, 
        df: pd.DataFrame, 
        columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """Calculate correlation matrix for specified columns."""
        if columns:
            df = df[columns]
        return df.corr()
    
    def find_correlated_features(
        self, 
        df: pd.DataFrame, 
        target_column: str,
        threshold: float = 0.3
    ) -> List[Tuple[str, float]]:
        """Find features correlated with target column."""
        correlations = []
        for col in df.columns:
            if col != target_column and df[col].dtype in ['float64', 'int64', 'float32', 'int32']:
                corr = df[target_column].corr(df[col])
                if abs(corr) >= threshold:
                    correlations.append((col, corr))
        
        # Sort by absolute correlation
        correlations.sort(key=lambda x: abs(x[1]), reverse=True)
        return correlations
    
    def compare_groups(
        self,
        df: pd.DataFrame,
        group_column: str,
        value_column: str,
        groups: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Compare value distributions across groups."""
        if groups is None:
            groups = df[group_column].unique().tolist()
        
        results = {}
        for group in groups:
            values = df[df[group_column] == group][value_column].dropna()
            results[group] = self.calculate_basic_stats(values.tolist())
        
        # ANOVA test if more than 2 groups
        if len(groups) > 2:
            group_data = [
                df[df[group_column] == g][value_column].dropna().values 
                for g in groups
            ]
            if all(len(g) > 0 for g in group_data):
                f_stat, p_value = stats.f_oneway(*group_data)
                results["anova"] = {"f_statistic": f_stat, "p_value": p_value}
        
        # T-test for 2 groups
        elif len(groups) == 2:
            g1 = df[df[group_column] == groups[0]][value_column].dropna().values
            g2 = df[df[group_column] == groups[1]][value_column].dropna().values
            if len(g1) > 0 and len(g2) > 0:
                t_stat, p_value = stats.ttest_ind(g1, g2)
                results["ttest"] = {"t_statistic": t_stat, "p_value": p_value}
        
        return results
    
    def detect_outliers(
        self, 
        values: List[float], 
        method: str = "iqr"
    ) -> List[int]:
        """Detect outliers in data."""
        arr = np.array(values)
        
        if method == "iqr":
            q1 = np.percentile(arr, 25)
            q3 = np.percentile(arr, 75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            outlier_indices = np.where((arr < lower) | (arr > upper))[0]
        elif method == "zscore":
            z_scores = np.abs(stats.zscore(arr))
            outlier_indices = np.where(z_scores > 3)[0]
        else:
            outlier_indices = []
        
        return outlier_indices.tolist()
    
    def calculate_percentile_ranges(
        self,
        df: pd.DataFrame,
        columns: List[str],
        percentiles: List[int] = [10, 25, 50, 75, 90]
    ) -> Dict[str, Dict[str, float]]:
        """Calculate percentile ranges for multiple columns."""
        result = {}
        for col in columns:
            if col in df.columns:
                values = df[col].dropna()
                if len(values) > 0:
                    result[col] = {
                        f"p{p}": float(np.percentile(values, p))
                        for p in percentiles
                    }
        return result
