"""
Unit tests for Phillips Curve analysis module.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from src.analysis.phillips_curve import PhillipsCurveAnalysis


class TestPhillipsCurveAnalysis:
    """Test cases for PhillipsCurveAnalysis class."""

    @pytest.fixture
    def sample_data(self):
        """Create sample Phillips Curve data."""
        dates = pd.date_range('2000-01-01', periods=120, freq='M')
        np.random.seed(42)

        data = pd.DataFrame({
            'unemployment_rate': np.random.uniform(4, 10, 120),
            'core_inflation': np.random.uniform(1, 5, 120),
            'cpi_inflation': np.random.uniform(0.5, 6, 120),
        }, index=dates)

        return data

    @pytest.fixture
    def analysis(self, sample_data):
        """Create PhillipsCurveAnalysis instance."""
        return PhillipsCurveAnalysis(sample_data)

    def test_initialization(self, analysis, sample_data):
        """Test that analysis initializes properly."""
        assert analysis is not None
        assert len(analysis.data) == len(sample_data)
        assert 'unemployment_rate' in analysis.data.columns
        assert len(analysis.inflation_cols) > 0

    def test_initialization_missing_columns(self):
        """Test that initialization fails with missing required columns."""
        bad_data = pd.DataFrame({'foo': [1, 2, 3]})
        with pytest.raises(ValueError):
            PhillipsCurveAnalysis(bad_data)

    def test_analyze_period(self, analysis):
        """Test period analysis."""
        results = analysis.analyze_period(
            '2000-01-01',
            '2005-12-31',
            inflation_measure='core_inflation'
        )

        assert 'regression' in results
        assert 'correlation' in results
        assert 'n_obs' in results
        assert results['n_obs'] > 0

    def test_compare_periods(self, analysis):
        """Test period comparison."""
        periods = {
            'period1': ('2000-01-01', '2004-12-31'),
            'period2': ('2005-01-01', '2009-12-31'),
        }

        comparison = analysis.compare_periods(
            periods=periods,
            inflation_measure='core_inflation'
        )

        assert isinstance(comparison, pd.DataFrame)
        assert len(comparison) == 2
        assert 'slope' in comparison.columns
        assert 'r_squared' in comparison.columns

    def test_rolling_analysis(self, analysis):
        """Test rolling window analysis."""
        rolling = analysis.rolling_analysis(
            window_years=3,
            inflation_measure='core_inflation'
        )

        assert isinstance(rolling, pd.DataFrame)
        assert 'slope' in rolling.columns
        assert len(rolling) > 0

    def test_test_flattening(self, analysis):
        """Test flattening statistical test."""
        results = analysis.test_flattening(
            early_period=('2000-01-01', '2004-12-31'),
            late_period=('2005-01-01', '2009-12-31'),
            inflation_measure='core_inflation'
        )

        assert 'early_slope' in results
        assert 'late_slope' in results
        assert 'slope_difference' in results
        assert 'p_value' in results
        assert 'significant_flattening' in results
        assert isinstance(results['significant_flattening'], bool)

    def test_get_period_data(self, analysis):
        """Test getting data for specific period."""
        periods = {
            'test_period': ('2000-01-01', '2004-12-31')
        }

        period_data = analysis.get_period_data('test_period', periods)

        assert isinstance(period_data, pd.DataFrame)
        assert len(period_data) > 0

    def test_summary_report(self, analysis):
        """Test summary report generation."""
        # Run some analyses first
        analysis.compare_periods(
            periods={
                'period1': ('2000-01-01', '2004-12-31'),
                'period2': ('2005-01-01', '2009-12-31'),
            }
        )

        report = analysis.summary_report()

        assert isinstance(report, str)
        assert len(report) > 0
        assert 'PHILLIPS CURVE' in report
