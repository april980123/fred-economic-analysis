# FRED Data Series Reference

This document lists all FRED economic data series used in this project.

## Unemployment and Labor Market

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| UNRATE | unemployment_rate | Unemployment Rate (Seasonally Adjusted) | Monthly |
| NROU | nairu | Natural Rate of Unemployment (Long-Term) | Quarterly |
| CIVPART | labor_force_participation | Labor Force Participation Rate | Monthly |
| PAYEMS | nonfarm_payrolls | All Employees: Total Nonfarm Payrolls | Monthly |
| AHETPI | avg_hourly_earnings | Average Hourly Earnings of Production Employees | Monthly |

## Inflation Measures

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| CPIAUCSL | cpi_all | Consumer Price Index for All Urban Consumers: All Items | Monthly |
| CPILFESL | cpi_core | CPI for All Urban Consumers: All Items Less Food & Energy | Monthly |
| PCEPI | pce_all | Personal Consumption Expenditures: Chain-type Price Index | Monthly |
| PCEPILFE | pce_core | PCE Excluding Food and Energy (Core PCE) | Monthly |

## Monetary Policy

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| DFF | fed_funds_rate | Federal Funds Effective Rate | Daily |
| DFEDTARU | fed_funds_target_upper | Federal Funds Target Range - Upper Limit | Daily |
| DFEDTARL | fed_funds_target_lower | Federal Funds Target Range - Lower Limit | Daily |
| M2SL | m2_money_supply | M2 Money Stock | Monthly |

## Treasury Rates and Yield Curve

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| GS10 | treasury_10y | 10-Year Treasury Constant Maturity Rate | Daily |
| GS2 | treasury_2y | 2-Year Treasury Constant Maturity Rate | Daily |
| GS5 | treasury_5y | 5-Year Treasury Constant Maturity Rate | Daily |
| TB3MS | treasury_3m | 3-Month Treasury Bill Rate | Daily |
| T10Y2Y | treasury_spread_10y2y | 10-Year Treasury Minus 2-Year Treasury Yield | Daily |

## Financial Conditions

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| BAMLH0A0HYM2 | high_yield_spread | ICE BofA US High Yield Index Option-Adjusted Spread | Daily |
| VIXCLS | vix | CBOE Volatility Index (VIX) | Daily |
| SP500 | sp500 | S&P 500 Index | Daily |

## Economic Activity

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| GDPC1 | gdp_real | Real Gross Domestic Product | Quarterly |
| GDP | gdp_nominal | Gross Domestic Product | Quarterly |
| INDPRO | industrial_production | Industrial Production Index | Monthly |
| TCU | capacity_utilization | Capacity Utilization: Total Industry | Monthly |

## Housing Market

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| CSUSHPISA | house_price_index | S&P/Case-Shiller U.S. National Home Price Index | Monthly |
| MSPUS | median_home_price | Median Sales Price of Houses Sold for the United States | Quarterly |
| HOUST | housing_starts | Housing Starts: Total: New Privately Owned Units Started | Monthly |
| MORTGAGE30US | mortgage_rate_30y | 30-Year Fixed Rate Mortgage Average | Weekly |

## Recession Indicator

| Series ID | Friendly Name | Description | Frequency |
|-----------|--------------|-------------|-----------|
| USREC | recession_indicator | NBER-based Recession Indicators (1 = recession, 0 = expansion) | Monthly |

## Usage in Code

You can access these series using their friendly names:

```python
from src.data.data_loader import EconomicDataLoader

loader = EconomicDataLoader()

# Get unemployment rate
unemployment = loader.get_series_by_name("unemployment_rate")

# Get CPI inflation
cpi = loader.get_series_by_name("cpi_all")
```

Or use the pre-built data loading methods:

```python
# Get Phillips Curve data (unemployment + inflation)
phillips_data = loader.load_phillips_curve_data(
    start_date="2000-01-01",
    end_date="2024-12-31"
)

# Get yield curve data
yield_curve = loader.load_yield_curve_data()

# Get monetary policy data
monetary = loader.load_monetary_policy_data()
```

## Data Sources

All data is sourced from the Federal Reserve Economic Data (FRED) database:
- Website: https://fred.stlouisfed.org
- API Documentation: https://fred.stlouisfed.org/docs/api/fred/
- API Key Registration: https://fred.stlouisfed.org/docs/api/api_key.html

## Notes

- **Frequency**: Data series have different native frequencies (daily, monthly, quarterly). The data loader handles resampling when needed.
- **Seasonality**: Most series are seasonally adjusted where applicable (indicated by 'SA' in the description).
- **Updates**: FRED data is regularly updated. Use `force_refresh=True` in the client to get the latest data.
- **Availability**: Historical availability varies by series. Some series (like VIX) start in the 1990s, while others (like unemployment) go back to 1948.
