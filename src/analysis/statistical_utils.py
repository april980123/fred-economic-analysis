"""
Statistical utilities for economic analysis.

Provides common statistical functions including regression analysis,
correlation tests, and rolling window calculations.
"""
import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional
from scipy import stats
import statsmodels.api as sm
from statsmodels.regression.rolling import RollingOLS
import logging

logger = logging.getLogger(__name__)


def simple_ols_regression(
    x: pd.Series,
    y: pd.Series,
    add_constant: bool = True
) -> Dict:
    """
    Perform simple OLS regression.

    Args:
        x: Independent variable
        y: Dependent variable
        add_constant: Whether to add constant term (intercept)

    Returns:
        Dictionary with regression results including:
        - slope, intercept, r_squared, p_value, std_err
        - fitted_values, residuals
        - model (statsmodels result object)
    """
    # Remove NaN values
    data = pd.DataFrame({'x': x, 'y': y}).dropna()

    if len(data) < 3:
        raise ValueError("Insufficient data points for regression (need at least 3)")

    X = data['x'].values
    Y = data['y'].values

    if add_constant:
        X = sm.add_constant(X)

    # Fit model
    model = sm.OLS(Y, X).fit()

    # Extract results
    if add_constant:
        intercept = model.params[0]
        slope = model.params[1]
        slope_pvalue = model.pvalues[1]
        slope_stderr = model.bse[1]
    else:
        intercept = 0
        slope = model.params[0]
        slope_pvalue = model.pvalues[0]
        slope_stderr = model.bse[0]

    results = {
        'slope': slope,
        'intercept': intercept,
        'r_squared': model.rsquared,
        'adj_r_squared': model.rsquared_adj,
        'p_value': slope_pvalue,
        'std_err': slope_stderr,
        'n_obs': int(model.nobs),
        'fitted_values': model.fittedvalues,
        'residuals': model.resid,
        'model': model,
        'aic': model.aic,
        'bic': model.bic,
    }

    return results


def rolling_ols_regression(
    x: pd.Series,
    y: pd.Series,
    window: int,
    add_constant: bool = True
) -> pd.DataFrame:
    """
    Perform rolling window OLS regression.

    Args:
        x: Independent variable
        y: Dependent variable
        window: Rolling window size (in observations)
        add_constant: Whether to add constant term

    Returns:
        DataFrame with rolling regression coefficients and statistics
    """
    # Combine series and remove NaN
    data = pd.DataFrame({'x': x, 'y': y}).dropna()

    if len(data) < window:
        raise ValueError(f"Insufficient data: {len(data)} obs < window size {window}")

    # Prepare data for rolling regression
    X = data['x']
    Y = data['y']

    if add_constant:
        X = sm.add_constant(X)

    # Perform rolling regression
    rolling_model = RollingOLS(Y, X, window=window)
    rolling_results = rolling_model.fit()

    # Extract results
    if add_constant:
        results_df = pd.DataFrame({
            'intercept': rolling_results.params.iloc[:, 0],
            'slope': rolling_results.params.iloc[:, 1],
            'r_squared': rolling_results.rsquared,
        }, index=data.index)
    else:
        results_df = pd.DataFrame({
            'slope': rolling_results.params.iloc[:, 0],
            'r_squared': rolling_results.rsquared,
        }, index=data.index)

    return results_df


def calculate_correlation(
    x: pd.Series,
    y: pd.Series,
    method: str = 'pearson'
) -> Dict:
    """
    Calculate correlation between two series.

    Args:
        x: First series
        y: Second series
        method: Correlation method ('pearson', 'spearman', 'kendall')

    Returns:
        Dictionary with correlation coefficient and p-value
    """
    # Remove NaN values
    data = pd.DataFrame({'x': x, 'y': y}).dropna()

    if len(data) < 3:
        raise ValueError("Insufficient data points for correlation")

    if method == 'pearson':
        corr, pvalue = stats.pearsonr(data['x'], data['y'])
    elif method == 'spearman':
        corr, pvalue = stats.spearmanr(data['x'], data['y'])
    elif method == 'kendall':
        corr, pvalue = stats.kendalltau(data['x'], data['y'])
    else:
        raise ValueError(f"Unknown correlation method: {method}")

    return {
        'correlation': corr,
        'p_value': pvalue,
        'n_obs': len(data),
        'method': method
    }


def test_structural_break(
    x: pd.Series,
    y: pd.Series,
    breakpoint_index: int
) -> Dict:
    """
    Test for structural break using Chow test.

    Args:
        x: Independent variable
        y: Dependent variable
        breakpoint_index: Index at which to test for break

    Returns:
        Dictionary with test statistics
    """
    # Split data at breakpoint
    data = pd.DataFrame({'x': x, 'y': y}).dropna()

    if breakpoint_index >= len(data) or breakpoint_index < 2:
        raise ValueError("Invalid breakpoint index")

    data1 = data.iloc[:breakpoint_index]
    data2 = data.iloc[breakpoint_index:]

    # Fit models
    X_full = sm.add_constant(data['x'])
    X1 = sm.add_constant(data1['x'])
    X2 = sm.add_constant(data2['x'])

    model_full = sm.OLS(data['y'], X_full).fit()
    model1 = sm.OLS(data1['y'], X1).fit()
    model2 = sm.OLS(data2['y'], X2).fit()

    # Calculate Chow test statistic
    ssr_full = model_full.ssr
    ssr1 = model1.ssr
    ssr2 = model2.ssr
    ssr_combined = ssr1 + ssr2

    k = 2  # number of parameters (slope + intercept)
    n = len(data)

    f_stat = ((ssr_full - ssr_combined) / k) / (ssr_combined / (n - 2 * k))
    p_value = 1 - stats.f.cdf(f_stat, k, n - 2 * k)

    return {
        'f_statistic': f_stat,
        'p_value': p_value,
        'breakpoint': breakpoint_index,
        'ssr_full': ssr_full,
        'ssr_combined': ssr_combined,
        'significant': p_value < 0.05
    }


def calculate_moving_average(
    series: pd.Series,
    window: int,
    center: bool = False
) -> pd.Series:
    """
    Calculate moving average.

    Args:
        series: Input series
        window: Window size
        center: Whether to center the window

    Returns:
        Series with moving average
    """
    return series.rolling(window=window, center=center).mean()


def calculate_hpfilter(
    series: pd.Series,
    lamb: float = 129600
) -> Tuple[pd.Series, pd.Series]:
    """
    Apply Hodrick-Prescott filter to extract trend and cycle.

    Args:
        series: Input series
        lamb: Smoothing parameter (129600 for monthly data, 1600 for quarterly)

    Returns:
        Tuple of (trend, cycle) components
    """
    from statsmodels.tsa.filters.hp_filter import hpfilter

    # Remove NaN values
    clean_series = series.dropna()

    if len(clean_series) < 4:
        raise ValueError("Insufficient data for HP filter")

    cycle, trend = hpfilter(clean_series, lamb=lamb)

    return trend, cycle


def calculate_confidence_interval(
    data: pd.Series,
    confidence: float = 0.95
) -> Tuple[float, float]:
    """
    Calculate confidence interval for mean.

    Args:
        data: Input series
        confidence: Confidence level (default 0.95 for 95% CI)

    Returns:
        Tuple of (lower_bound, upper_bound)
    """
    clean_data = data.dropna()

    if len(clean_data) < 2:
        raise ValueError("Insufficient data for confidence interval")

    mean = clean_data.mean()
    stderr = clean_data.std() / np.sqrt(len(clean_data))
    margin = stderr * stats.t.ppf((1 + confidence) / 2, len(clean_data) - 1)

    return (mean - margin, mean + margin)


def lag_variable(
    series: pd.Series,
    lags: int
) -> pd.DataFrame:
    """
    Create lagged versions of a series.

    Args:
        series: Input series
        lags: Number of lags to create

    Returns:
        DataFrame with original and lagged series
    """
    df = pd.DataFrame({f'lag_{i}': series.shift(i) for i in range(lags + 1)})
    df.rename(columns={'lag_0': 'original'}, inplace=True)
    return df


def calculate_summary_statistics(series: pd.Series) -> Dict:
    """
    Calculate comprehensive summary statistics.

    Args:
        series: Input series

    Returns:
        Dictionary with various statistics
    """
    clean_series = series.dropna()

    return {
        'mean': clean_series.mean(),
        'median': clean_series.median(),
        'std': clean_series.std(),
        'min': clean_series.min(),
        'max': clean_series.max(),
        'q25': clean_series.quantile(0.25),
        'q75': clean_series.quantile(0.75),
        'skewness': stats.skew(clean_series),
        'kurtosis': stats.kurtosis(clean_series),
        'n_obs': len(clean_series),
        'n_missing': series.isna().sum(),
    }
