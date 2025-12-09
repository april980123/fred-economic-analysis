"""
Data loading and preprocessing utilities for economic analysis.
"""
import logging
from typing import Optional, Tuple, Dict
import pandas as pd
import numpy as np
from src.data.fred_client import FREDClient
import config

logger = logging.getLogger(__name__)


class EconomicDataLoader:
    """
    High-level interface for loading and preprocessing economic data.

    Provides convenient methods for common economic datasets with
    automatic preprocessing and validation.
    """

    def __init__(self, fred_client: Optional[FREDClient] = None):
        """
        Initialize data loader.

        Args:
            fred_client: FREDClient instance. If None, creates new one.
        """
        self.client = fred_client or FREDClient()

    def load_phillips_curve_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load data for Phillips Curve analysis.

        Returns unemployment rate and various inflation measures.

        Args:
            start_date: Start date for data
            end_date: End date for data

        Returns:
            DataFrame with columns: unemployment_rate, cpi_inflation, core_inflation, pce_inflation
        """
        logger.info("Loading Phillips Curve data...")

        series_to_fetch = {
            "unemployment_rate": config.FRED_SERIES["unemployment_rate"],
            "cpi_all": config.FRED_SERIES["cpi_all"],
            "cpi_core": config.FRED_SERIES["cpi_core"],
            "pce_core": config.FRED_SERIES["pce_core"],
        }

        # Fetch raw data
        data = {}
        for name, series_id in series_to_fetch.items():
            data[name] = self.client.get_series(
                series_id,
                start_date=start_date,
                end_date=end_date
            )

        df = pd.DataFrame(data)

        # Calculate year-over-year inflation rates
        df["cpi_inflation"] = self._calculate_inflation(df["cpi_all"])
        df["core_inflation"] = self._calculate_inflation(df["cpi_core"])
        df["pce_inflation"] = self._calculate_inflation(df["pce_core"])

        # Drop raw price index columns
        df = df.drop(columns=["cpi_all", "cpi_core", "pce_core"])

        # Remove rows with NaN (from inflation calculation)
        df = df.dropna()

        logger.info(f"Loaded Phillips Curve data: {len(df)} observations")
        return df

    def load_yield_curve_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load yield curve data for recession prediction analysis.

        Args:
            start_date: Start date for data
            end_date: End date for data

        Returns:
            DataFrame with treasury rates and spreads
        """
        logger.info("Loading yield curve data...")

        series_to_fetch = {
            "treasury_10y": config.FRED_SERIES["treasury_10y"],
            "treasury_2y": config.FRED_SERIES["treasury_2y"],
            "treasury_5y": config.FRED_SERIES["treasury_5y"],
            "treasury_3m": config.FRED_SERIES["treasury_3m"],
            "recession": config.FRED_SERIES["recession_indicator"],
        }

        data = {}
        for name, series_id in series_to_fetch.items():
            data[name] = self.client.get_series(
                series_id,
                start_date=start_date,
                end_date=end_date
            )

        df = pd.DataFrame(data)

        # Calculate spreads
        df["spread_10y_2y"] = df["treasury_10y"] - df["treasury_2y"]
        df["spread_10y_3m"] = df["treasury_10y"] - df["treasury_3m"]

        df = df.dropna()

        logger.info(f"Loaded yield curve data: {len(df)} observations")
        return df

    def load_monetary_policy_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load monetary policy indicators.

        Args:
            start_date: Start date for data
            end_date: End date for data

        Returns:
            DataFrame with Fed funds rate, inflation, and unemployment
        """
        logger.info("Loading monetary policy data...")

        series_to_fetch = {
            "fed_funds_rate": config.FRED_SERIES["fed_funds_rate"],
            "unemployment_rate": config.FRED_SERIES["unemployment_rate"],
            "cpi_core": config.FRED_SERIES["cpi_core"],
            "m2_money_supply": config.FRED_SERIES["m2_money_supply"],
        }

        data = {}
        for name, series_id in series_to_fetch.items():
            data[name] = self.client.get_series(
                series_id,
                start_date=start_date,
                end_date=end_date
            )

        df = pd.DataFrame(data)

        # Calculate inflation
        df["core_inflation"] = self._calculate_inflation(df["cpi_core"])
        df = df.drop(columns=["cpi_core"])

        # Calculate M2 growth rate
        df["m2_growth"] = df["m2_money_supply"].pct_change(periods=12) * 100

        df = df.dropna()

        logger.info(f"Loaded monetary policy data: {len(df)} observations")
        return df

    def load_labor_market_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load comprehensive labor market indicators.

        Args:
            start_date: Start date for data
            end_date: End date for data

        Returns:
            DataFrame with labor market indicators
        """
        logger.info("Loading labor market data...")

        series_to_fetch = {
            "unemployment_rate": config.FRED_SERIES["unemployment_rate"],
            "nairu": config.FRED_SERIES["nairu"],
            "labor_force_participation": config.FRED_SERIES["labor_force_participation"],
            "nonfarm_payrolls": config.FRED_SERIES["nonfarm_payrolls"],
            "avg_hourly_earnings": config.FRED_SERIES["avg_hourly_earnings"],
        }

        data = {}
        for name, series_id in series_to_fetch.items():
            data[name] = self.client.get_series(
                series_id,
                start_date=start_date,
                end_date=end_date
            )

        df = pd.DataFrame(data)

        # Calculate unemployment gap
        df["unemployment_gap"] = df["unemployment_rate"] - df["nairu"]

        # Calculate payroll growth (month-over-month)
        df["payroll_growth"] = df["nonfarm_payrolls"].pct_change() * 100

        # Calculate wage growth (year-over-year)
        df["wage_growth"] = df["avg_hourly_earnings"].pct_change(periods=12) * 100

        df = df.dropna()

        logger.info(f"Loaded labor market data: {len(df)} observations")
        return df

    def load_financial_conditions_data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load financial conditions indicators.

        Args:
            start_date: Start date for data
            end_date: End date for data

        Returns:
            DataFrame with financial conditions indicators
        """
        logger.info("Loading financial conditions data...")

        series_to_fetch = {
            "high_yield_spread": config.FRED_SERIES["high_yield_spread"],
            "vix": config.FRED_SERIES["vix"],
            "sp500": config.FRED_SERIES["sp500"],
        }

        data = {}
        for name, series_id in series_to_fetch.items():
            try:
                data[name] = self.client.get_series(
                    series_id,
                    start_date=start_date,
                    end_date=end_date
                )
            except Exception as e:
                logger.warning(f"Could not load {series_id}: {e}")
                continue

        if not data:
            raise ValueError("No financial conditions data could be loaded")

        df = pd.DataFrame(data)
        df = df.dropna()

        logger.info(f"Loaded financial conditions data: {len(df)} observations")
        return df

    @staticmethod
    def _calculate_inflation(price_index: pd.Series, periods: int = 12) -> pd.Series:
        """
        Calculate year-over-year inflation rate from price index.

        Args:
            price_index: Price index series
            periods: Number of periods for comparison (default 12 for YoY)

        Returns:
            Inflation rate as percentage
        """
        return price_index.pct_change(periods=periods) * 100

    def get_series_by_name(self, name: str, **kwargs) -> pd.Series:
        """
        Get a series by its friendly name from config.

        Args:
            name: Friendly name from config.FRED_SERIES
            **kwargs: Additional arguments for get_series

        Returns:
            Series data
        """
        if name not in config.FRED_SERIES:
            raise ValueError(
                f"Unknown series name: {name}. "
                f"Available: {list(config.FRED_SERIES.keys())}"
            )

        series_id = config.FRED_SERIES[name]
        return self.client.get_series(series_id, **kwargs)

    def resample_to_quarterly(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Resample monthly data to quarterly averages.

        Args:
            df: DataFrame with datetime index

        Returns:
            Resampled DataFrame
        """
        return df.resample('Q').mean()

    def resample_to_monthly(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Resample daily data to monthly averages.

        Args:
            df: DataFrame with datetime index

        Returns:
            Resampled DataFrame
        """
        return df.resample('M').mean()
