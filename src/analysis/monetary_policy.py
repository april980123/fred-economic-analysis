"""
Monetary Policy Transmission analysis module.

Analyzes how Federal Reserve policy (interest rates) affects
the real economy (inflation, unemployment, growth).
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from src.analysis.statistical_utils import (
    simple_ols_regression,
    calculate_correlation,
    lag_variable,
    calculate_summary_statistics
)

logger = logging.getLogger(__name__)


class MonetaryPolicyAnalysis:
    """
    Comprehensive monetary policy transmission analysis.

    Analyzes how Fed Funds rate changes affect inflation,
    unemployment, and economic growth with various lags.
    """

    def __init__(self, data: pd.DataFrame):
        """
        Initialize monetary policy analysis.

        Args:
            data: DataFrame with fed_funds_rate and economic indicators
        """
        self.data = data.copy()
        self.results = {}

        # Validate required columns
        required_cols = ['fed_funds_rate']
        if not all(col in self.data.columns for col in required_cols):
            raise ValueError(f"Data must contain: {required_cols}")

        logger.info(f"Initialized monetary policy analysis with {len(self.data)} observations")

    def analyze_policy_response(
        self,
        target_variable: str,
        max_lag_months: int = 24,
        policy_var: str = 'fed_funds_rate'
    ) -> pd.DataFrame:
        """
        Analyze how a target variable responds to policy changes with various lags.

        Args:
            target_variable: Variable to analyze (e.g., 'core_inflation', 'unemployment_rate')
            max_lag_months: Maximum lag to test
            policy_var: Policy variable (default: fed_funds_rate)

        Returns:
            DataFrame with correlation/regression results for each lag
        """
        if target_variable not in self.data.columns:
            raise ValueError(f"{target_variable} not found in data")

        logger.info(f"Analyzing {target_variable} response to {policy_var}")

        results = []

        for lag in range(0, max_lag_months + 1):
            # Lag the policy variable
            policy_lagged = self.data[policy_var].shift(lag)

            # Align data
            analysis_data = pd.DataFrame({
                'policy': policy_lagged,
                'target': self.data[target_variable]
            }).dropna()

            if len(analysis_data) < 30:  # Need sufficient data
                continue

            # Calculate correlation
            try:
                corr = calculate_correlation(
                    analysis_data['policy'],
                    analysis_data['target']
                )

                # Run regression
                reg = simple_ols_regression(
                    analysis_data['policy'],
                    analysis_data['target']
                )

                results.append({
                    'lag_months': lag,
                    'correlation': corr['correlation'],
                    'corr_pvalue': corr['p_value'],
                    'regression_slope': reg['slope'],
                    'regression_pvalue': reg['p_value'],
                    'r_squared': reg['r_squared'],
                    'n_obs': len(analysis_data)
                })

            except Exception as e:
                logger.warning(f"Error at lag {lag}: {e}")
                continue

        results_df = pd.DataFrame(results)

        # Find optimal lag (highest absolute correlation)
        if len(results_df) > 0:
            optimal_idx = results_df['correlation'].abs().idxmax()
            optimal_lag = results_df.loc[optimal_idx, 'lag_months']
            logger.info(f"Optimal lag for {target_variable}: {optimal_lag} months")

        self.results[f'{target_variable}_response'] = results_df

        return results_df

    def analyze_taylor_rule(
        self,
        inflation_col: str = 'core_inflation',
        unemployment_col: str = 'unemployment_rate',
        natural_rate: float = 5.0,
        inflation_target: float = 2.0
    ) -> Dict:
        """
        Analyze Fed's policy relative to Taylor Rule.

        Taylor Rule: FFR = r* + π + 0.5(π - π*) + 0.5(y - y*)
        Simplified: FFR = 1 + inflation + 0.5(inflation - target) + 0.5(unemployment_gap)

        Args:
            inflation_col: Inflation measure column
            unemployment_col: Unemployment column
            natural_rate: Natural unemployment rate
            inflation_target: Fed's inflation target

        Returns:
            Dictionary with Taylor Rule analysis
        """
        if inflation_col not in self.data.columns or unemployment_col not in self.data.columns:
            raise ValueError("Required columns not found")

        logger.info("Analyzing Taylor Rule deviations")

        # Calculate Taylor Rule prescription
        inflation = self.data[inflation_col]
        unemployment_gap = self.data[unemployment_col] - natural_rate

        taylor_rule_rate = (
            1.0 +  # Real neutral rate
            inflation +
            0.5 * (inflation - inflation_target) +
            0.5 * unemployment_gap
        )

        # Compare to actual Fed Funds rate
        actual_rate = self.data['fed_funds_rate']
        deviation = actual_rate - taylor_rule_rate

        # Create analysis DataFrame
        analysis_df = pd.DataFrame({
            'actual_ffr': actual_rate,
            'taylor_rule_ffr': taylor_rule_rate,
            'deviation': deviation,
            'inflation': inflation,
            'unemployment': self.data[unemployment_col]
        })

        # Calculate summary statistics
        stats = {
            'mean_deviation': deviation.mean(),
            'std_deviation': deviation.std(),
            'correlation_actual_taylor': calculate_correlation(
                actual_rate.dropna(),
                taylor_rule_rate.dropna()
            ),
            'periods_too_tight': (deviation > 1.0).sum(),
            'periods_too_loose': (deviation < -1.0).sum(),
            'total_periods': len(deviation.dropna())
        }

        results = {
            'data': analysis_df,
            'statistics': stats,
            'interpretation': self._interpret_taylor_rule(stats)
        }

        self.results['taylor_rule'] = results

        return results

    def identify_policy_regimes(
        self,
        policy_var: str = 'fed_funds_rate',
        window: int = 12
    ) -> pd.DataFrame:
        """
        Identify periods of tightening vs easing.

        Args:
            policy_var: Policy variable to analyze
            window: Window for trend calculation (months)

        Returns:
            DataFrame with regime classifications
        """
        logger.info("Identifying policy regimes")

        # Calculate rate of change
        rate_change = self.data[policy_var].diff()
        rate_change_smoothed = rate_change.rolling(window=window).mean()

        # Classify regimes
        regimes = pd.DataFrame({
            'rate': self.data[policy_var],
            'rate_change': rate_change,
            'rate_change_smoothed': rate_change_smoothed
        })

        # Define regime
        def classify_regime(change):
            if pd.isna(change):
                return 'Unknown'
            elif change > 0.05:
                return 'Tightening'
            elif change < -0.05:
                return 'Easing'
            else:
                return 'Neutral'

        regimes['regime'] = rate_change_smoothed.apply(classify_regime)

        # Count regime changes
        regime_changes = (regimes['regime'] != regimes['regime'].shift()).sum()

        stats = {
            'total_regimes': regime_changes,
            'tightening_periods': (regimes['regime'] == 'Tightening').sum(),
            'easing_periods': (regimes['regime'] == 'Easing').sum(),
            'neutral_periods': (regimes['regime'] == 'Neutral').sum(),
        }

        self.results['policy_regimes'] = {
            'data': regimes,
            'statistics': stats
        }

        return regimes

    def analyze_rate_cycles(
        self,
        policy_var: str = 'fed_funds_rate'
    ) -> pd.DataFrame:
        """
        Identify complete rate cycles (trough to peak to trough).

        Args:
            policy_var: Policy variable to analyze

        Returns:
            DataFrame with cycle information
        """
        logger.info("Analyzing interest rate cycles")

        rates = self.data[policy_var].dropna()

        # Find local maxima and minima
        # Simple approach: look for direction changes
        rate_diff = rates.diff()
        direction_change = np.sign(rate_diff).diff()

        # Peaks: where direction changes from positive to negative
        peaks = direction_change < -1
        # Troughs: where direction changes from negative to positive
        troughs = direction_change > 1

        peak_dates = rates[peaks].index
        trough_dates = rates[troughs].index

        # Build cycles
        cycles = []
        for i in range(min(len(trough_dates) - 1, len(peak_dates))):
            if i < len(trough_dates) - 1 and i < len(peak_dates):
                trough_start = trough_dates[i]
                peak = peak_dates[i] if i < len(peak_dates) and peak_dates[i] > trough_start else None
                trough_end = trough_dates[i + 1] if peak and trough_dates[i + 1] > peak else None

                if peak and trough_end:
                    cycles.append({
                        'cycle_start': trough_start,
                        'cycle_peak': peak,
                        'cycle_end': trough_end,
                        'trough_rate': rates[trough_start],
                        'peak_rate': rates[peak],
                        'amplitude': rates[peak] - rates[trough_start],
                        'duration_months': ((trough_end - trough_start).days / 30)
                    })

        cycles_df = pd.DataFrame(cycles)

        self.results['rate_cycles'] = cycles_df

        return cycles_df

    def policy_effectiveness(
        self,
        inflation_col: str = 'core_inflation',
        unemployment_col: str = 'unemployment_rate',
        lag_months: int = 12
    ) -> Dict:
        """
        Assess overall policy effectiveness.

        Args:
            inflation_col: Inflation measure
            unemployment_col: Unemployment measure
            lag_months: Lag for transmission

        Returns:
            Dictionary with effectiveness metrics
        """
        logger.info("Assessing policy effectiveness")

        # Analyze transmission to inflation
        inflation_response = self.analyze_policy_response(
            inflation_col,
            max_lag_months=lag_months * 2
        )

        # Analyze transmission to unemployment
        unemployment_response = self.analyze_policy_response(
            unemployment_col,
            max_lag_months=lag_months * 2
        )

        # Find optimal lags
        inflation_optimal = inflation_response.loc[
            inflation_response['correlation'].abs().idxmax()
        ] if len(inflation_response) > 0 else None

        unemployment_optimal = unemployment_response.loc[
            unemployment_response['correlation'].abs().idxmax()
        ] if len(unemployment_response) > 0 else None

        results = {
            'inflation_transmission': {
                'optimal_lag_months': inflation_optimal['lag_months'] if inflation_optimal is not None else None,
                'correlation': inflation_optimal['correlation'] if inflation_optimal is not None else None,
                'r_squared': inflation_optimal['r_squared'] if inflation_optimal is not None else None
            },
            'unemployment_transmission': {
                'optimal_lag_months': unemployment_optimal['lag_months'] if unemployment_optimal is not None else None,
                'correlation': unemployment_optimal['correlation'] if unemployment_optimal is not None else None,
                'r_squared': unemployment_optimal['r_squared'] if unemployment_optimal is not None else None
            },
            'interpretation': self._interpret_effectiveness(
                inflation_optimal, unemployment_optimal
            )
        }

        self.results['policy_effectiveness'] = results

        return results

    @staticmethod
    def _interpret_taylor_rule(stats: Dict) -> str:
        """Interpret Taylor Rule analysis."""
        mean_dev = stats['mean_deviation']
        corr = stats['correlation_actual_taylor']['correlation']

        if abs(mean_dev) < 0.5:
            compliance = "closely following"
        elif abs(mean_dev) < 1.5:
            compliance = "moderately following"
        else:
            compliance = "deviating significantly from"

        if mean_dev > 0:
            stance = "tighter than prescribed"
        else:
            stance = "looser than prescribed"

        return (
            f"The Fed has been {compliance} the Taylor Rule prescription, "
            f"with rates averaging {abs(mean_dev):.2f}% {stance}. "
            f"Correlation between actual and Taylor Rule rates: {corr:.3f}."
        )

    @staticmethod
    def _interpret_effectiveness(inflation_opt, unemployment_opt) -> str:
        """Interpret policy effectiveness."""
        parts = []

        if inflation_opt is not None:
            lag = inflation_opt['lag_months']
            corr = inflation_opt['correlation']
            parts.append(
                f"Policy affects inflation with a {lag}-month lag "
                f"(correlation: {corr:.3f})"
            )

        if unemployment_opt is not None:
            lag = unemployment_opt['lag_months']
            corr = unemployment_opt['correlation']
            parts.append(
                f"Policy affects unemployment with a {lag}-month lag "
                f"(correlation: {corr:.3f})"
            )

        if parts:
            return ". ".join(parts) + "."
        else:
            return "Insufficient data for effectiveness analysis."

    def summary_report(self) -> str:
        """Generate text summary of monetary policy analysis."""
        lines = ["=" * 70]
        lines.append("MONETARY POLICY TRANSMISSION ANALYSIS")
        lines.append("=" * 70)
        lines.append(f"\nDataset: {len(self.data)} observations")
        lines.append(f"Period: {self.data.index[0]} to {self.data.index[-1]}")

        # Policy effectiveness
        if 'policy_effectiveness' in self.results:
            eff = self.results['policy_effectiveness']
            lines.append("\nPolicy Transmission:")
            if eff['inflation_transmission']['optimal_lag_months']:
                lines.append(f"  Inflation lag: {eff['inflation_transmission']['optimal_lag_months']} months")
                lines.append(f"  Inflation R²: {eff['inflation_transmission']['r_squared']:.3f}")
            if eff['unemployment_transmission']['optimal_lag_months']:
                lines.append(f"  Unemployment lag: {eff['unemployment_transmission']['optimal_lag_months']} months")
                lines.append(f"  Unemployment R²: {eff['unemployment_transmission']['r_squared']:.3f}")

        # Taylor Rule
        if 'taylor_rule' in self.results:
            tr = self.results['taylor_rule']
            lines.append("\nTaylor Rule Compliance:")
            lines.append(f"  Mean deviation: {tr['statistics']['mean_deviation']:.2f}%")
            lines.append(f"  {tr['interpretation']}")

        # Policy regimes
        if 'policy_regimes' in self.results:
            pr = self.results['policy_regimes']
            stats = pr['statistics']
            lines.append("\nPolicy Regimes:")
            lines.append(f"  Tightening periods: {stats['tightening_periods']}")
            lines.append(f"  Easing periods: {stats['easing_periods']}")
            lines.append(f"  Neutral periods: {stats['neutral_periods']}")

        lines.append("\n" + "=" * 70)

        return "\n".join(lines)
