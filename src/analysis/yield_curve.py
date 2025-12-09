"""
Yield Curve analysis module.

Analyzes Treasury yield spreads as recession predictors.
The yield curve (especially 10Y-2Y spread) is a well-known leading
indicator of economic recessions.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from datetime import timedelta
from src.analysis.statistical_utils import (
    simple_ols_regression,
    calculate_correlation,
    calculate_summary_statistics
)

logger = logging.getLogger(__name__)


class YieldCurveAnalysis:
    """
    Comprehensive yield curve analysis for recession prediction.

    Analyzes Treasury spreads (10Y-2Y, 10Y-3M) and their relationship
    with economic recessions.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize yield curve analysis.

        Args:
            data: DataFrame with treasury rates and recession indicator
        """
        self.data = data.copy()
        self.results = {}

        # Validate required columns
        required_cols = ['treasury_10y', 'treasury_2y']
        if not all(col in self.data.columns for col in required_cols):
            raise ValueError(f"Data must contain: {required_cols}")

        logger.info(f"Initialized yield curve analysis with {len(self.data)} observations")

    def identify_inversions(
        self,
        spread_col: str = 'spread_10y_2y',
        threshold: float = 0.0
    ) -> pd.DataFrame:
        """
        Identify periods when the yield curve is inverted.

        Args:
            spread_col: Name of spread column
            threshold: Threshold for inversion (default 0.0)

        Returns:
            DataFrame with inversion periods
        """
        if spread_col not in self.data.columns:
            raise ValueError(f"Column {spread_col} not found in data")

        logger.info(f"Identifying inversions in {spread_col}")

        # Mark inversions
        inversions = self.data[spread_col] < threshold

        # Find contiguous inversion periods
        inversion_starts = inversions & ~inversions.shift(1, fill_value=False)
        inversion_ends = inversions & ~inversions.shift(-1, fill_value=False)

        starts = self.data[inversion_starts].index
        ends = self.data[inversion_ends].index

        # Build inversion periods DataFrame
        periods = []
        for start, end in zip(starts, ends):
            period_data = self.data[start:end]
            periods.append({
                'start_date': start,
                'end_date': end,
                'duration_days': (end - start).days,
                'min_spread': period_data[spread_col].min(),
                'avg_spread': period_data[spread_col].mean(),
                'max_depth': abs(period_data[spread_col].min())
            })

        inversions_df = pd.DataFrame(periods)

        self.results['inversions'] = inversions_df

        return inversions_df

    def predict_recessions(
        self,
        spread_col: str = 'spread_10y_2y',
        lead_months: int = 12,
        inversion_threshold: float = 0.0
    ) -> pd.DataFrame:
        """
        Analyze yield curve's ability to predict recessions.

        Args:
            spread_col: Spread column to analyze
            lead_months: How many months ahead to predict
            inversion_threshold: Threshold for inversion

        Returns:
            DataFrame with prediction metrics
        """
        if 'recession' not in self.data.columns:
            raise ValueError("Recession indicator not available in data")

        logger.info(f"Analyzing recession prediction with {lead_months}-month lead")

        # Create lagged spread (spread now predicts recession in future)
        spread = self.data[spread_col]
        future_recession = self.data['recession'].shift(-lead_months)

        # Align data
        analysis_data = pd.DataFrame({
            'spread': spread,
            'future_recession': future_recession,
            'inverted': spread < inversion_threshold
        }).dropna()

        # Calculate prediction metrics
        true_positives = ((analysis_data['inverted']) &
                         (analysis_data['future_recession'] == 1)).sum()
        false_positives = ((analysis_data['inverted']) &
                          (analysis_data['future_recession'] == 0)).sum()
        true_negatives = ((~analysis_data['inverted']) &
                         (analysis_data['future_recession'] == 0)).sum()
        false_negatives = ((~analysis_data['inverted']) &
                          (analysis_data['future_recession'] == 1)).sum()

        # Calculate metrics
        total = len(analysis_data)
        accuracy = (true_positives + true_negatives) / total
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        results = {
            'lead_months': lead_months,
            'true_positives': int(true_positives),
            'false_positives': int(false_positives),
            'true_negatives': int(true_negatives),
            'false_negatives': int(false_negatives),
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'total_observations': total
        }

        self.results['prediction_metrics'] = results

        return pd.DataFrame([results])

    def analyze_recession_timing(
        self,
        spread_col: str = 'spread_10y_2y'
    ) -> pd.DataFrame:
        """
        Analyze timing between yield curve inversions and recessions.

        Args:
            spread_col: Spread column to analyze

        Returns:
            DataFrame with timing analysis for each recession
        """
        if 'recession' not in self.data.columns:
            raise ValueError("Recession indicator not available")

        logger.info("Analyzing inversion-to-recession timing")

        # Identify recession periods
        recession_starts = (
            (self.data['recession'] == 1) &
            (self.data['recession'].shift(1, fill_value=0) == 0)
        )

        recession_start_dates = self.data[recession_starts].index

        # For each recession, find preceding inversion
        timing_results = []

        for rec_start in recession_start_dates:
            # Look back up to 3 years for an inversion
            lookback_data = self.data[rec_start - timedelta(days=1095):rec_start]

            # Find last inversion before recession
            inverted = lookback_data[spread_col] < 0

            if inverted.any():
                # Find when inversion first occurred
                first_inversion = inverted[inverted].index[0]
                last_inversion = inverted[inverted].index[-1]

                lead_time_first = (rec_start - first_inversion).days
                lead_time_last = (rec_start - last_inversion).days

                min_spread = lookback_data.loc[inverted, spread_col].min()

                timing_results.append({
                    'recession_start': rec_start,
                    'first_inversion_date': first_inversion,
                    'last_inversion_date': last_inversion,
                    'lead_time_days_first': lead_time_first,
                    'lead_time_months_first': lead_time_first / 30,
                    'lead_time_days_last': lead_time_last,
                    'lead_time_months_last': lead_time_last / 30,
                    'max_inversion_depth': abs(min_spread)
                })
            else:
                timing_results.append({
                    'recession_start': rec_start,
                    'first_inversion_date': None,
                    'last_inversion_date': None,
                    'lead_time_days_first': None,
                    'lead_time_months_first': None,
                    'lead_time_days_last': None,
                    'lead_time_months_last': None,
                    'max_inversion_depth': None
                })

        timing_df = pd.DataFrame(timing_results)

        self.results['recession_timing'] = timing_df

        return timing_df

    def correlation_with_growth(
        self,
        spread_col: str = 'spread_10y_2y',
        gdp_col: str = 'gdp_real'
    ) -> Dict:
        """
        Analyze correlation between yield spread and economic growth.

        Args:
            spread_col: Spread column
            gdp_col: GDP column (if available)

        Returns:
            Dictionary with correlation results
        """
        if gdp_col not in self.data.columns:
            logger.warning(f"{gdp_col} not available in data")
            return {}

        logger.info("Analyzing spread-growth correlation")

        # Calculate GDP growth rate
        gdp_growth = self.data[gdp_col].pct_change(periods=4) * 100  # YoY quarterly

        # Align data
        analysis_data = pd.DataFrame({
            'spread': self.data[spread_col],
            'gdp_growth': gdp_growth
        }).dropna()

        # Correlation analysis
        correlation = calculate_correlation(
            analysis_data['spread'],
            analysis_data['gdp_growth']
        )

        # Regression
        regression = simple_ols_regression(
            analysis_data['spread'],
            analysis_data['gdp_growth']
        )

        results = {
            'correlation': correlation,
            'regression': regression,
            'interpretation': self._interpret_spread_growth_relationship(
                correlation['correlation'],
                regression['slope']
            )
        }

        self.results['spread_growth_correlation'] = results

        return results

    def current_status(self, spread_col: str = 'spread_10y_2y') -> Dict:
        """
        Get current yield curve status and recession probability.

        Args:
            spread_col: Spread column to analyze

        Returns:
            Dictionary with current status
        """
        if len(self.data) == 0:
            raise ValueError("No data available")

        # Get most recent data
        latest = self.data.iloc[-1]
        latest_30d = self.data.iloc[-30:]  # Last 30 observations

        current_spread = latest[spread_col]
        avg_spread_30d = latest_30d[spread_col].mean()

        # Determine status
        is_inverted = current_spread < 0
        recently_inverted = avg_spread_30d < 0

        # Historical context
        all_time_avg = self.data[spread_col].mean()
        percentile = (self.data[spread_col] < current_spread).sum() / len(self.data) * 100

        status = {
            'date': latest.name,
            'current_spread': current_spread,
            'avg_30d': avg_spread_30d,
            'is_inverted': is_inverted,
            'recently_inverted': recently_inverted,
            'historical_avg': all_time_avg,
            'current_percentile': percentile,
            'interpretation': self._interpret_current_status(
                current_spread, is_inverted, percentile
            )
        }

        return status

    @staticmethod
    def _interpret_spread_growth_relationship(corr: float, slope: float) -> str:
        """Interpret spread-growth correlation."""
        if corr > 0.3:
            return (
                f"Strong positive correlation ({corr:.3f}): "
                "Higher spreads (steeper curve) associated with stronger growth."
            )
        elif corr < -0.3:
            return (
                f"Strong negative correlation ({corr:.3f}): "
                "Inverted curve (negative spread) associated with weaker growth."
            )
        else:
            return (
                f"Weak correlation ({corr:.3f}): "
                "Spread is not a strong predictor of growth in this dataset."
            )

    @staticmethod
    def _interpret_current_status(spread: float, inverted: bool, percentile: float) -> str:
        """Interpret current yield curve status."""
        if inverted:
            if spread < -0.5:
                risk_level = "HIGH"
                timeframe = "6-18 months"
            elif spread < -0.2:
                risk_level = "MODERATE"
                timeframe = "12-24 months"
            else:
                risk_level = "ELEVATED"
                timeframe = "18+ months"

            return (
                f"⚠ YIELD CURVE INVERTED (spread: {spread:.2f}%)\n"
                f"   Recession risk: {risk_level}\n"
                f"   Historical lead time: {timeframe}\n"
                f"   Current spread at {percentile:.1f}th percentile"
            )
        else:
            if spread > 2.0:
                status = "VERY STEEP (strong growth expected)"
            elif spread > 1.0:
                status = "STEEP (normal/positive outlook)"
            elif spread > 0.5:
                status = "NORMAL (stable conditions)"
            else:
                status = "FLAT (monitor closely)"

            return (
                f"✓ Yield curve positive (spread: {spread:.2f}%)\n"
                f"   Status: {status}\n"
                f"   Current spread at {percentile:.1f}th percentile"
            )

    def summary_report(self) -> str:
        """Generate text summary of yield curve analysis."""
        lines = ["=" * 70]
        lines.append("YIELD CURVE ANALYSIS SUMMARY")
        lines.append("=" * 70)
        lines.append(f"\nDataset: {len(self.data)} observations")
        lines.append(f"Period: {self.data.index[0]} to {self.data.index[-1]}")

        # Inversions
        if 'inversions' in self.results:
            inv = self.results['inversions']
            lines.append(f"\n{len(inv)} inversion periods identified")
            if len(inv) > 0:
                lines.append(f"Average duration: {inv['duration_days'].mean():.0f} days")
                lines.append(f"Average depth: {inv['avg_spread'].mean():.2f}%")

        # Prediction metrics
        if 'prediction_metrics' in self.results:
            pm = self.results['prediction_metrics']
            lines.append(f"\nRecession Prediction Performance:")
            lines.append(f"  Accuracy: {pm['accuracy']:.1%}")
            lines.append(f"  Precision: {pm['precision']:.1%}")
            lines.append(f"  Recall: {pm['recall']:.1%}")

        # Recession timing
        if 'recession_timing' in self.results:
            rt = self.results['recession_timing']
            valid_timing = rt[rt['lead_time_months_first'].notna()]
            if len(valid_timing) > 0:
                lines.append(f"\nRecession Lead Times:")
                lines.append(f"  Average: {valid_timing['lead_time_months_first'].mean():.1f} months")
                lines.append(f"  Range: {valid_timing['lead_time_months_first'].min():.1f} - {valid_timing['lead_time_months_first'].max():.1f} months")

        lines.append("\n" + "=" * 70)

        return "\n".join(lines)
