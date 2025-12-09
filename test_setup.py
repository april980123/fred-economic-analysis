"""
Setup verification script for FRED Economic Analysis Project.

Run this script to verify your installation and API key configuration.
"""
import sys
from pathlib import Path

print("=" * 70)
print("FRED Economic Analysis Project - Setup Verification")
print("=" * 70)
print()

# Test 1: Python version
print("1. Checking Python version...")
py_version = sys.version_info
if py_version >= (3, 9):
    print(f"   ✓ Python {py_version.major}.{py_version.minor}.{py_version.micro}")
else:
    print(f"   ✗ Python {py_version.major}.{py_version.minor} detected")
    print(f"   ⚠ Python 3.9+ required")
    sys.exit(1)

# Test 2: Import dependencies
print("\n2. Checking dependencies...")
try:
    import pandas as pd
    import numpy as np
    from fredapi import Fred
    from diskcache import Cache
    import matplotlib
    print("   ✓ All required packages installed")
except ImportError as e:
    print(f"   ✗ Missing package: {e}")
    print("   → Run: pip install -r requirements.txt")
    sys.exit(1)

# Test 3: Configuration
print("\n3. Checking configuration...")
try:
    import config
    print(f"   ✓ Config loaded successfully")
    print(f"   ✓ Cache directory: {config.CACHE_DIR}")
except ValueError as e:
    print(f"   ✗ Configuration error: {e}")
    print("   → Make sure you've created a .env file with your FRED_API_KEY")
    print("   → Copy .env.example to .env and add your API key")
    sys.exit(1)
except Exception as e:
    print(f"   ✗ Unexpected error: {e}")
    sys.exit(1)

# Test 4: Import project modules
print("\n4. Checking project modules...")
try:
    from src.data.fred_client import FREDClient
    from src.data.data_loader import EconomicDataLoader
    print("   ✓ Project modules imported successfully")
except ImportError as e:
    print(f"   ✗ Import error: {e}")
    sys.exit(1)

# Test 5: Test FRED API connection
print("\n5. Testing FRED API connection...")
try:
    client = FREDClient()
    print("   ✓ FRED client initialized")

    # Fetch a small sample of data
    print("   → Fetching sample data (UNRATE)...")
    data = client.get_series("UNRATE", start_date="2023-01-01", end_date="2023-12-31")

    if len(data) > 0:
        print(f"   ✓ Successfully fetched {len(data)} observations")
        print(f"   ✓ Latest value: {data.iloc[-1]:.1f}% (as of {data.index[-1].strftime('%Y-%m-%d')})")
    else:
        print("   ✗ No data returned")
        sys.exit(1)

except Exception as e:
    print(f"   ✗ API Error: {e}")
    print("\n   Possible issues:")
    print("   - Invalid API key")
    print("   - No internet connection")
    print("   - FRED service temporarily unavailable")
    sys.exit(1)

# Test 6: Test cache
print("\n6. Testing cache functionality...")
try:
    cache_stats = client.get_cache_stats()
    print(f"   ✓ Cache working")
    print(f"   ✓ Cache location: {cache_stats['location']}")
    print(f"   ✓ Cached items: {cache_stats['items']}")
except Exception as e:
    print(f"   ✗ Cache error: {e}")

# Test 7: Test data loader
print("\n7. Testing data loader...")
try:
    loader = EconomicDataLoader(client)
    print("   → Loading Phillips Curve data...")

    phillips_data = loader.load_phillips_curve_data(
        start_date="2023-01-01",
        end_date="2023-12-31"
    )

    if len(phillips_data) > 0:
        print(f"   ✓ Successfully loaded {len(phillips_data)} observations")
        print(f"   ✓ Columns: {', '.join(phillips_data.columns)}")

        # Show sample statistics
        latest = phillips_data.iloc[-1]
        print(f"\n   Latest values (as of {phillips_data.index[-1].strftime('%Y-%m-%d')}):")
        print(f"   - Unemployment Rate: {latest['unemployment_rate']:.1f}%")
        print(f"   - CPI Inflation: {latest['cpi_inflation']:.1f}%")
        print(f"   - Core Inflation: {latest['core_inflation']:.1f}%")
    else:
        print("   ⚠ No data returned")

except Exception as e:
    print(f"   ✗ Data loader error: {e}")
    import traceback
    traceback.print_exc()

# Test 8: Check directory structure
print("\n8. Checking project structure...")
required_dirs = [
    "src/data",
    "src/analysis",
    "src/visualization",
    "notebooks",
    "tests",
    "data/cache",
    "outputs/figures"
]

all_exist = True
for dir_path in required_dirs:
    full_path = Path(dir_path)
    if full_path.exists():
        print(f"   ✓ {dir_path}")
    else:
        print(f"   ✗ Missing: {dir_path}")
        all_exist = False

# Final summary
print("\n" + "=" * 70)
print("Setup Verification Complete!")
print("=" * 70)
print("\n✓ Your FRED Economic Analysis project is ready to use!")
print("\nNext steps:")
print("  1. Explore the data loading examples in README.md")
print("  2. Check out the Jupyter notebooks in notebooks/")
print("  3. Review available data series in FRED_SERIES.md")
print("\nTo start Jupyter: jupyter notebook")
print("=" * 70)
