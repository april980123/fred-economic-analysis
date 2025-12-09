# FRED Economic Analysis Project

A Python-based analytical framework for exploring key economic questions using Federal Reserve Economic Data (FRED). This project demonstrates important economic relationships like the Phillips Curve, yield curve inversion, and monetary policy transmission.

## Project Overview

This project provides tools and analyses for:

1. **Phillips Curve Analysis** - Demonstrating the flattening of the unemployment-inflation relationship over time
2. **Yield Curve Analysis** - Using Treasury spreads as recession predictors
3. **Monetary Policy Transmission** - Analyzing how Fed policy affects the economy
4. **Labor Market Dynamics** - Tracking employment, wages, and participation
5. **Financial Conditions** - Monitoring credit spreads and market volatility

## Features

- Robust FRED API client with intelligent caching
- Pre-built data loaders for common economic analyses
- Statistical analysis tools for econometric modeling
- Publication-quality visualizations
- Jupyter notebooks with detailed explanations
- Comprehensive documentation

## Project Structure

```
interview_project/
├── src/                      # Source code
│   ├── data/                 # Data fetching and processing
│   │   ├── fred_client.py    # FRED API wrapper with caching
│   │   └── data_loader.py    # High-level data loading functions
│   ├── analysis/             # Statistical analysis modules
│   └── visualization/        # Plotting utilities
├── notebooks/                # Jupyter notebooks with analyses
├── tests/                    # Unit tests
├── data/cache/              # Cached FRED data
├── outputs/figures/         # Generated visualizations
├── config.py                # Configuration and constants
├── requirements.txt         # Python dependencies
├── FRED_SERIES.md          # Data series reference
└── README.md               # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.9 or higher
- pip (Python package installer)
- FRED API key (free, see below)

### 2. Get a FRED API Key

1. Visit https://fred.stlouisfed.org/docs/api/api_key.html
2. Click "Request API Key"
3. Sign in or create a free account
4. Fill out the API key request form
5. Copy your API key

### 3. Install Dependencies

```bash
# Activate your virtual environment (if using one)
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install required packages
pip install -r requirements.txt
```

### 4. Configure API Key

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API key
# Replace 'your_api_key_here' with your actual FRED API key
```

Your `.env` file should look like:
```
FRED_API_KEY=your_actual_api_key_here
CACHE_DIR=data/cache
CACHE_SIZE_LIMIT=1000000000
CACHE_EXPIRY_DAYS=7
```

### 5. Verify Installation

Run a quick test to verify everything is working:

```bash
python test_setup.py
```

This will:
- Test the FRED API connection
- Fetch sample data
- Display basic statistics
- Verify the cache is working

## Quick Start

### Using the Data Loader

```python
from src.data.data_loader import EconomicDataLoader

# Initialize loader
loader = EconomicDataLoader()

# Load Phillips Curve data (unemployment + inflation)
phillips_data = loader.load_phillips_curve_data(
    start_date="2000-01-01",
    end_date="2024-12-31"
)

print(phillips_data.head())
```

### Using the FRED Client Directly

```python
from src.data.fred_client import FREDClient

# Initialize client
client = FREDClient()

# Fetch unemployment rate
unemployment = client.get_series("UNRATE", start_date="2020-01-01")

# Fetch multiple series
series_ids = ["UNRATE", "CPIAUCSL", "DFF"]
data = client.get_multiple_series(series_ids)

# Get series information
info = client.get_series_info("UNRATE")
print(info)
```

### Exploring Jupyter Notebooks

```bash
# Start Jupyter
jupyter notebook

# Open notebooks/ directory
# Start with: 01_phillips_curve.ipynb
```

## Key Economic Analyses

### 1. Phillips Curve Flattening

The Phillips Curve traditionally showed an inverse relationship between unemployment and inflation. This project demonstrates how this relationship has weakened over time:

- Pre-1990s: Strong negative correlation
- Post-2000s: Flatter curve, weaker relationship
- Implications for monetary policy

### 2. Yield Curve as Recession Predictor

Analysis of Treasury yield spreads (10Y-2Y, 10Y-3M) as leading indicators:

- Inversions (negative spreads) predict recessions 6-18 months ahead
- Historical accuracy and false positives
- Current yield curve status

### 3. Monetary Policy Transmission

How Federal Reserve policy affects the real economy:

- Fed Funds rate changes → inflation and unemployment responses
- Time lags in policy transmission
- Taylor Rule analysis

## Data Sources

All data is sourced from FRED (Federal Reserve Economic Data):
- **Website**: https://fred.stlouisfed.org
- **API Docs**: https://fred.stlouisfed.org/docs/api/fred/
- **Data Series Reference**: See [FRED_SERIES.md](FRED_SERIES.md)

## Caching

The FRED client automatically caches API responses to:
- Reduce API calls and improve performance
- Work offline with previously fetched data
- Comply with API rate limits

Cache settings in `.env`:
- `CACHE_DIR`: Where to store cached data (default: data/cache)
- `CACHE_SIZE_LIMIT`: Maximum cache size in bytes (default: 1GB)
- `CACHE_EXPIRY_DAYS`: Days until cache expires (default: 7)

Clear cache programmatically:
```python
from src.data.fred_client import FREDClient

client = FREDClient()
client.clear_cache()
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_fred_client.py
```

### Adding New Analyses

1. Add new series codes to `config.py` in `FRED_SERIES` dict
2. Create data loading method in `src/data/data_loader.py`
3. Implement analysis in `src/analysis/`
4. Create Jupyter notebook in `notebooks/`
5. Add tests in `tests/`

## Troubleshooting

### API Key Issues

**Error**: `FRED_API_KEY not found in environment variables`

**Solution**:
1. Make sure you created a `.env` file (not `.env.example`)
2. Check that your API key is on the line: `FRED_API_KEY=your_key_here`
3. Verify no extra spaces around the `=` sign

### Import Errors

**Error**: `ModuleNotFoundError: No module named 'fredapi'`

**Solution**: Install dependencies with `pip install -r requirements.txt`

### Data Fetch Errors

**Error**: `ConnectionError: Failed to fetch UNRATE`

**Solution**:
1. Check your internet connection
2. Verify your API key is valid
3. Check FRED service status at https://fred.stlouisfed.org

### Cache Issues

If data seems stale or incorrect:
```python
# Force refresh from API
data = client.get_series("UNRATE", force_refresh=True)

# Or clear entire cache
client.clear_cache()
```

## Contributing

To extend this project:
1. Follow the existing code structure
2. Add docstrings to all functions
3. Include type hints
4. Write tests for new functionality
5. Update documentation

## License

This project is for educational and research purposes.

## References

- Federal Reserve Economic Data: https://fred.stlouisfed.org
- FRED API Documentation: https://fred.stlouisfed.org/docs/api/
- Phillips Curve Literature: [Add relevant papers]
- Yield Curve Research: [Add relevant papers]

## Next Steps

After completing Phase 1 setup:

**Phase 2**: Implement core Phillips Curve analysis
- Statistical regression models
- Time-period segmentation
- Visualization of curve flattening

**Phase 3**: Add yield curve and monetary policy analyses

**Phase 4**: Create interactive dashboards

**Phase 5**: Polish and presentation
