"""
Example usage of the FRED Economic Analysis project.

This script demonstrates basic usage of the data loading and analysis tools.
"""
from src.data.data_loader import EconomicDataLoader
from src.data.fred_client import FREDClient
import matplotlib.pyplot as plt
import config

def main():
    print("FRED Economic Analysis - Example Usage")
    print("=" * 70)

    # Initialize data loader
    print("\n1. Initializing data loader...")
    loader = EconomicDataLoader()
    print("   ✓ Data loader ready")

    # Example 1: Load Phillips Curve data
    print("\n2. Loading Phillips Curve data (2000-2024)...")
    phillips_data = loader.load_phillips_curve_data(
        start_date="2000-01-01",
        end_date="2024-12-31"
    )
    print(f"   ✓ Loaded {len(phillips_data)} observations")
    print("\n   First few rows:")
    print(phillips_data.head())
    print("\n   Latest values:")
    print(phillips_data.tail(1))

    # Example 2: Load yield curve data
    print("\n3. Loading yield curve data (2010-2024)...")
    yield_curve = loader.load_yield_curve_data(
        start_date="2010-01-01",
        end_date="2024-12-31"
    )
    print(f"   ✓ Loaded {len(yield_curve)} observations")
    print("\n   Latest yield curve:")
    latest = yield_curve.iloc[-1]
    print(f"   - 10Y Treasury: {latest['treasury_10y']:.2f}%")
    print(f"   - 2Y Treasury: {latest['treasury_2y']:.2f}%")
    print(f"   - Spread (10Y-2Y): {latest['spread_10y_2y']:.2f}%")
    if latest['spread_10y_2y'] < 0:
        print("   ⚠ Yield curve is INVERTED (potential recession signal)")

    # Example 3: Plot Phillips Curve
    print("\n4. Creating Phillips Curve visualization...")
    plt.figure(figsize=(12, 8))

    # Plot different time periods with different colors
    periods = {
        "2000-2009": ("2000-01-01", "2009-12-31", "blue", "2000s"),
        "2010-2019": ("2010-01-01", "2019-12-31", "green", "2010s"),
        "2020-2024": ("2020-01-01", "2024-12-31", "red", "2020s"),
    }

    for period_name, (start, end, color, label) in periods.items():
        period_data = phillips_data[start:end]
        plt.scatter(
            period_data["unemployment_rate"],
            period_data["core_inflation"],
            alpha=0.5,
            c=color,
            label=label,
            s=30
        )

    plt.xlabel("Unemployment Rate (%)", fontsize=12)
    plt.ylabel("Core Inflation Rate (% YoY)", fontsize=12)
    plt.title("Phillips Curve: Unemployment vs Inflation (2000-2024)", fontsize=14, fontweight="bold")
    plt.legend()
    plt.grid(True, alpha=0.3)

    # Save figure
    output_path = config.FIGURES_DIR / "phillips_curve_example.png"
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    print(f"   ✓ Saved plot to: {output_path}")

    # Example 4: Get specific series
    print("\n5. Fetching specific economic indicators...")
    unemployment = loader.get_series_by_name("unemployment_rate", start_date="2023-01-01")
    fed_funds = loader.get_series_by_name("fed_funds_rate", start_date="2023-01-01")

    print(f"   ✓ Latest Unemployment Rate: {unemployment.iloc[-1]:.1f}%")
    print(f"   ✓ Latest Fed Funds Rate: {fed_funds.iloc[-1]:.2f}%")

    # Example 5: Cache information
    print("\n6. Cache statistics...")
    cache_stats = loader.client.get_cache_stats()
    print(f"   - Cached items: {cache_stats['items']}")
    print(f"   - Cache size: {cache_stats['size']:,} bytes")
    print(f"   - Cache location: {cache_stats['location']}")

    # Example 6: Available series
    print("\n7. Available economic series:")
    print(f"   Total series configured: {len(config.FRED_SERIES)}")
    print("\n   Sample series:")
    for i, (name, code) in enumerate(list(config.FRED_SERIES.items())[:10]):
        print(f"   - {name:30s} → {code}")
    print(f"   ... and {len(config.FRED_SERIES) - 10} more (see FRED_SERIES.md)")

    print("\n" + "=" * 70)
    print("Example complete!")
    print("\nNext steps:")
    print("  - Explore the Jupyter notebooks in notebooks/")
    print("  - Review FRED_SERIES.md for all available data series")
    print("  - Check README.md for detailed documentation")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure you've:")
        print("  1. Created a .env file with your FRED_API_KEY")
        print("  2. Installed all dependencies: pip install -r requirements.txt")
        print("  3. Run test_setup.py to verify your configuration")
        raise
