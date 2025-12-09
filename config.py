"""
Configuration settings for the FRED Economic Analysis project.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

# Ensure directories exist
CACHE_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# FRED API Configuration
FRED_API_KEY = os.getenv("FRED_API_KEY")
if not FRED_API_KEY:
    raise ValueError(
        "FRED_API_KEY not found in environment variables. "
        "Please copy .env.example to .env and add your API key. "
        "Get one at: https://fred.stlouisfed.org/docs/api/api_key.html"
    )

# Cache settings
CACHE_SIZE_LIMIT = int(os.getenv("CACHE_SIZE_LIMIT", 1000000000))  # 1GB default
CACHE_EXPIRY_DAYS = int(os.getenv("CACHE_EXPIRY_DAYS", 7))

# Data settings
DEFAULT_START_DATE = os.getenv("DEFAULT_START_DATE", "1960-01-01")
DEFAULT_END_DATE = os.getenv("DEFAULT_END_DATE", "2024-12-31")

# FRED Series Codes - Economic Indicators
FRED_SERIES = {
    # Unemployment and Labor Market
    "unemployment_rate": "UNRATE",
    "nairu": "NROU",
    "labor_force_participation": "CIVPART",
    "nonfarm_payrolls": "PAYEMS",
    "avg_hourly_earnings": "AHETPI",

    # Inflation
    "cpi_all": "CPIAUCSL",
    "cpi_core": "CPILFESL",
    "pce_core": "PCEPILFE",
    "pce_all": "PCEPI",

    # Monetary Policy
    "fed_funds_rate": "DFF",
    "fed_funds_target_upper": "DFEDTARU",
    "fed_funds_target_lower": "DFEDTARL",
    "m2_money_supply": "M2SL",

    # Treasury Rates (Yield Curve)
    "treasury_10y": "GS10",
    "treasury_2y": "GS2",
    "treasury_5y": "GS5",
    "treasury_3m": "TB3MS",
    "treasury_spread_10y2y": "T10Y2Y",

    # Financial Conditions
    "high_yield_spread": "BAMLH0A0HYM2",
    "vix": "VIXCLS",
    "sp500": "SP500",

    # Economic Activity
    "gdp_real": "GDPC1",
    "gdp_nominal": "GDP",
    "industrial_production": "INDPRO",
    "capacity_utilization": "TCU",

    # Housing
    "house_price_index": "CSUSHPISA",
    "median_home_price": "MSPUS",
    "housing_starts": "HOUST",
    "mortgage_rate_30y": "MORTGAGE30US",

    # Recession Indicator
    "recession_indicator": "USREC",
}

# Series descriptions for documentation
SERIES_DESCRIPTIONS = {
    "UNRATE": "Unemployment Rate (Seasonally Adjusted)",
    "NROU": "Natural Rate of Unemployment (Long-Term)",
    "CPIAUCSL": "Consumer Price Index for All Urban Consumers: All Items",
    "CPILFESL": "Consumer Price Index: All Items Less Food & Energy",
    "DFF": "Federal Funds Effective Rate",
    "GS10": "10-Year Treasury Constant Maturity Rate",
    "GS2": "2-Year Treasury Constant Maturity Rate",
    "T10Y2Y": "10-Year Treasury Minus 2-Year Treasury Yield Spread",
    "BAMLH0A0HYM2": "ICE BofA US High Yield Index Option-Adjusted Spread",
}

# Analysis parameters
PHILLIPS_CURVE_PERIODS = {
    "pre_1990": ("1960-01-01", "1989-12-31"),
    "1990s": ("1990-01-01", "1999-12-31"),
    "2000s": ("2000-01-01", "2009-12-31"),
    "2010s": ("2010-01-01", "2019-12-31"),
    "post_2020": ("2020-01-01", "2024-12-31"),
}

# Plotting defaults
PLOT_STYLE = "seaborn-v0_8-darkgrid"
FIGURE_SIZE = (12, 8)
DPI = 300
