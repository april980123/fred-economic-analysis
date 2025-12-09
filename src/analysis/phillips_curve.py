"""
Phillips Curve analysis module.

Analyzes the relationship between unemployment and inflation,
demonstrating the flattening of the Phillips Curve over time.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from src.analysis.statistical_utils import (
    simple_ols_regression,
    rolling_ols_regression,
    calculate_correlation,
    test_structural_break,
    calculate_summary_statistics
)
import config

logger = logging.getLogger(__name__)


class PhillipsCurveAnalysis:
    """
    Comprehensive Phillips Curve analysis.

    Analyzes the relationship between unemployment and inflation
    across different time periods to demonstrate curve flattening.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize Phillips Curve analysis.

        Args:
            data: DataFrame with 'unemployment_rate' and inflation columns
        """
        self.data = data.copy()
        self.results = {}

        # Validate required columns
        required_cols = ['unemployment_rate']
        if not all(col in self.data.columns for col in required_cols):
            raise ValueError(f"Data must contain: {required_cols}")

        # Identify inflation columns
        self.inflation_cols = [
            col for col in ['cpi_inflation', 'core_inflation', 'pce_inflation']
            if col in self.data.columns
        ]

        if not self.inflation_cols:
            raise ValueError("Data must contain at least one inflation measure")

        logger.info(f"Initialized Phillips Curve analysis with {len(self.data)} observations")

    def analyze_period(
        self,
        start_date: str,
        end_date: str,
        inflation_measure: str = 'core_inflation'
    ) -> Dict:
        """
        Analyze Phillips Curve for a specific time period.

        Args:
            start_date: Period start date
            end_date: Period end date
            inflation_measure: Which inflation measure to use

        Returns:
            Dictionary with analysis results
        """
        # Filter data for period
        period_data = self.data[start_date:end_date].copy()

        if len(period_data) < 10:
            logger.warning(f"Limited data for period {start_date} to {end_date}")
            return {}

        # Get unemployment and inflation
        unemployment = period_data['unemployment_rate']
        inflation = period_data[inflation_measure]

        # Run regression
        regression = simple_ols_regression(unemployment, inflation)

        # Calculate correlation
        correlation = calculate_correlation(unemployment, inflation)

        # Summary statistics
        unemp_stats = calculate_summary_statistics(unemployment)
        infl_stats = calculate_summary_statistics(inflation)

        results = {
            'period': f"{start_date} to {end_date}",
            'start_date': start_date,
            'end_date': end_date,
            'n_obs': len(period_data),
            'inflation_measure': inflation_measure,
            'regression': regression,
            'correlation': correlation,
            'unemployment_stats': unemp_stats,
            'inflation_stats': infl_stats,
            'data': period_data,
        }

        return results

    def compare_periods(
        self,
        periods: Optional[Dict[str, Tuple[str, str]]] = None,
        inflation_measure: str = 'core_inflation'
    ) -> pd.DataFrame:
        """
        Compare Phillips Curve across multiple time periods.

        Args:
            periods: Dictionary mapping period names to (start, end) tuples.
                    If None, uses default periods from config.
            inflation_measure: Which inflation measure to use

        Returns:
            DataFrame comparing key statistics across periods
        """
        if periods is None:
            periods = config.PHILLIPS_CURVE_PERIODS

        logger.info(f"Comparing {len(periods)} time periods")

        results_list = []

        for period_name, (start, end) in periods.items():
            try:
                period_results = self.analyze_period(start, end, inflation_measure)

                if period_results:
                    summary = {
                        'period': period_name,
                        'start': start,
                        'end': end,
                        'n_obs': period_results['n_obs'],
                        'slope': period_results['regression']['slope'],
                        'slope_stderr': period_results['regression']['std_err'],
                        'slope_pvalue': period_results['regression']['p_value'],
                        'r_squared': period_results['regression']['r_squared'],
                        'correlation': period_results['correlation']['correlation'],
                        'avg_unemployment': period_results['unemployment_stats']['mean'],
                        'avg_inflation': period_results['inflation_stats']['mean'],
                        'std_unemployment': period_results['unemployment_stats']['std'],
                        'std_inflation': period_results['inflation_stats']['std'],
                    }
                    results_list.append(summary)

            except Exception as e:
                logger.warning(f"Error analyzing period {period_name}: {e}")
                continue

        comparison_df = pd.DataFrame(results_list)

        # Store results
        self.results['period_comparison'] = comparison_df

        return comparison_df

    def rolling_analysis(
        self,
        window_years: int = 10,
        inflation_measure: str = 'core_inflation'
    ) -> pd.DataFrame:
        """
        Perform rolling window Phillips Curve analysis.

        Args:
            window_years: Rolling window size in years
            inflation_measure: Which inflation measure to use

        Returns:
            DataFrame with rolling regression coefficients
        """
        logger.info(f"Running rolling {window_years}-year analysis")

        # Convert years to months (approximate)
        window_months = window_years * 12

        # Get data
        unemployment = self.data['unemployment_rate']
        inflation = self.data[inflation_measure]

        # Perform rolling regression
        rolling_results = rolling_ols_regression(
            unemployment,
            inflation,
            window=window_months
        )

        # Store results
        self.results['rolling_analysis'] = rolling_results

        return rolling_results

    def test_flattening(
        self,
        early_period: Tuple[str, str],
        late_period: Tuple[str, str],
        inflation_measure: str = 'core_inflation'
    ) -> Dict:
        """
        Test whether the Phillips Curve has significantly flattened.

        Compares slope between early and late periods.

        Args:
            early_period: (start, end) for early period
            late_period: (start, end) for late period
            inflation_measure: Which inflation measure to use

        Returns:
            Dictionary with test results
        """
        logger.info("Testing for Phillips Curve flattening")

        # Analyze both periods
        early_results = self.analyze_period(
            early_period[0], early_period[1], inflation_measure
        )
        late_results = self.analyze_period(
            late_period[0], late_period[1], inflation_measure
        )

        # Extract slopes and standard errors
        early_slope = early_results['regression']['slope']
        late_slope = late_results['regression']['slope']

        early_se = early_results['regression']['std_err']
        late_se = late_results['regression']['std_err']

        # Calculate difference and test statistic
        slope_difference = late_slope - early_slope
        se_difference = np.sqrt(early_se**2 + late_se**2)
        t_stat = slope_difference / se_difference

        # Two-tailed test
        from scipy.stats import t as t_dist
        df = early_results['n_obs'] + late_results['n_obs'] - 4
        p_value = 2 * (1 - t_dist.cdf(abs(t_stat), df))

        # Determine if flattening is significant
        flattened = (slope_difference > 0) and (p_value < 0.05)

        results = {
            'early_period': early_period,
            'late_period': late_period,
            'early_slope': early_slope,
            'late_slope': late_slope,
            'slope_difference': slope_difference,
            'percentage_change': (slope_difference / abs(early_slope)) * 100,
            't_statistic': t_stat,
            'p_value': p_value,
            'significant_flattening': flattened,
            'interpretation': self._interpret_flattening(
                early_slope, late_slope, flattened
            )
        }

        self.results['flattening_test'] = results

        return results

    def analyze_nairu_gap(self) -> pd.DataFrame:
        """
        Analyze inflation response to unemployment gap (U - NAIRU).

        Requires NAIRU data in the dataset.

        Returns:
            DataFrame with gap analysis results
        """
        if 'nairu' not in self.data.columns:
            raise ValueError("NAIRU data not available in dataset")

        logger.info("Analyzing unemployment gap (U - NAIRU)")

        # Calculate unemployment gap
        self.data['unemployment_gap'] = (
            self.data['unemployment_rate'] - self.data['nairu']
        )

        results = {}

        for inflation_col in self.inflation_cols:
            # Regression of inflation on unemployment gap
            gap = self.data['unemployment_gap'].dropna()
            inflation = self.data[inflation_col].dropna()

            # Align series
            aligned = pd.DataFrame({
                'gap': gap,
                'inflation': inflation
            }).dropna()

            if len(aligned) > 10:
                regression = simple_ols_regression(
                    aligned['gap'],
                    aligned['inflation']
                )
                results[inflation_col] = regression

        self.results['nairu_gap_analysis'] = results

        return pd.DataFrame({
            col: {
                'slope': res['slope'],
                'r_squared': res['r_squared'],
                'p_value': res['p_value']
            }
            for col, res in results.items()
        }).T

    def get_period_data(
        self,
        period_name: str,
        periods: Optional[Dict[str, Tuple[str, str]]] = None
    ) -> pd.DataFrame:
        """
        Get data for a specific period.

        Args:
            period_name: Name of the period
            periods: Period definitions (uses config default if None)

        Returns:
            DataFrame with period data
        """
        if periods is None:
            periods = config.PHILLIPS_CURVE_PERIODS

        if period_name not in periods:
            raise ValueError(f"Unknown period: {period_name}")

        start, end = periods[period_name]
        return self.data[start:end]

    @staticmethod
    def _interpret_flattening(
        early_slope: float,
        late_slope: float,
        is_significant: bool
    ) -> str:
        """Generate interpretation of flattening test."""
        abs_late = abs(late_slope)
        abs_early = abs(early_slope)

        if is_significant and abs_late < abs_early:
            magnitude = ((abs_early - abs_late) / abs_early) * 100
            return (
                f"The Phillips Curve has significantly flattened. "
                f"The slope has become {magnitude:.1f}% less steep, "
                f"indicating a weaker relationship between unemployment and inflation."
            )
        elif not is_significant:
            return (
                "No statistically significant flattening detected. "
                "The relationship between unemployment and inflation "
                "has not changed significantly between periods."
            )
        else:
            return (
                "The Phillips Curve has become steeper, "
                "indicating a stronger unemployment-inflation relationship."
            )

    def summary_report(self) -> str:
        """
        Generate a text summary of all analyses.

        Returns:
            Formatted summary string
        """
        lines = ["=" * 70]
        lines.append("PHILLIPS CURVE ANALYSIS SUMMARY")
        lines.append("=" * 70)
        lines.append(f"\nDataset: {len(self.data)} observations")
        lines.append(f"Period: {self.data.index[0]} to {self.data.index[-1]}")
        lines.append(f"Inflation measures: {', '.join(self.inflation_cols)}")

        # Period comparison
        if 'period_comparison' in self.results:
            lines.append("\n" + "-" * 70)
            lines.append("PERIOD COMPARISON")
            lines.append("-" * 70)
            comp = self.results['period_comparison']
            for _, row in comp.iterrows():
                lines.append(f"\n{row['period']}:")
                lines.append(f"  Slope: {row['slope']:.4f} (p={row['slope_pvalue']:.4f})")
                lines.append(f"  R²: {row['r_squared']:.4f}")
                lines.append(f"  Correlation: {row['correlation']:.4f}")
                lines.append(f"  Avg Unemployment: {row['avg_unemployment']:.2f}%")
                lines.append(f"  Avg Inflation: {row['avg_inflation']:.2f}%")

        # Flattening test
        if 'flattening_test' in self.results:
            lines.append("\n" + "-" * 70)
            lines.append("FLATTENING TEST")
            lines.append("-" * 70)
            test = self.results['flattening_test']
            lines.append(f"\nEarly slope: {test['early_slope']:.4f}")
            lines.append(f"Late slope: {test['late_slope']:.4f}")
            lines.append(f"Change: {test['percentage_change']:.1f}%")
            lines.append(f"P-value: {test['p_value']:.4f}")
            lines.append(f"\n{test['interpretation']}")

        lines.append("\n" + "=" * 70)

        return "\n".join(lines)
