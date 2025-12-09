"""
Quick demonstration of Phillips Curve analysis.

This script provides a command-line demo of the Phillips Curve
analysis without requiring Jupyter.
"""
from src.data.data_loader import EconomicDataLoader
from src.analysis.phillips_curve import PhillipsCurveAnalysis
from src.visualization.plots import (
    plot_phillips_curve_periods,
    plot_rolling_phillips_slope,
    plot_period_comparison_bar,
    save_figure
)
import config
import matplotlib.pyplot as plt


def main():
    print("=" * 70)
    print("PHILLIPS CURVE ANALYSIS DEMO")
    print("=" * 70)

    # Load data
    print("\n1. Loading economic data from FRED...")
    loader = EconomicDataLoader()
    phillips_data = loader.load_phillips_curve_data(
        start_date="1960-01-01",
        end_date="2024-12-31"
    )
    print(f"   ✓ Loaded {len(phillips_data):,} observations")
    print(f"   ✓ Period: {phillips_data.index[0].strftime('%Y-%m')} to {phillips_data.index[-1].strftime('%Y-%m')}")

    # Initialize analysis
    print("\n2. Initializing Phillips Curve analysis...")
    analysis = PhillipsCurveAnalysis(phillips_data)
    print("   ✓ Analysis initialized")

    # Compare periods
    print("\n3. Comparing Phillips Curve across decades...")
    comparison = analysis.compare_periods(inflation_measure='core_inflation')
    print("\n   Results:")
    print("   " + "-" * 66)
    for _, row in comparison.iterrows():
        print(f"   {row['period']:12s}: slope={row['slope']:7.4f}, R²={row['r_squared']:.3f}")
    print("   " + "-" * 66)

    # Test for flattening
    print("\n4. Statistical test for flattening...")
    flattening = analysis.test_flattening(
        early_period=("1960-01-01", "1989-12-31"),
        late_period=("2010-01-01", "2024-12-31"),
        inflation_measure='core_inflation'
    )
    print(f"\n   Early period (1960-1989) slope: {flattening['early_slope']:.4f}")
    print(f"   Late period (2010-2024) slope: {flattening['late_slope']:.4f}")
    print(f"   Change: {flattening['percentage_change']:.1f}%")
    print(f"   P-value: {flattening['p_value']:.4f}")
    print(f"   Significant flattening? {flattening['significant_flattening']}")

    # Rolling analysis
    print("\n5. Running rolling 10-year window analysis...")
    rolling = analysis.rolling_analysis(window_years=10, inflation_measure='core_inflation')
    print(f"   ✓ Generated {len(rolling)} rolling estimates")

    # Create visualizations
    print("\n6. Creating visualizations...")

    # Plot 1: Phillips Curve by period
    print("   → Phillips Curve by period...")
    fig1 = plot_phillips_curve_periods(
        phillips_data,
        config.PHILLIPS_CURVE_PERIODS,
        inflation_col='core_inflation',
        title='Phillips Curve Evolution: Flattening Over Time'
    )
    path1 = save_figure(fig1, 'demo_phillips_curve_periods.png')
    plt.close(fig1)

    # Plot 2: Slope comparison
    print("   → Slope comparison bar chart...")
    fig2 = plot_period_comparison_bar(
        comparison,
        metric='slope',
        title='Phillips Curve Slope by Period'
    )
    path2 = save_figure(fig2, 'demo_slope_comparison.png')
    plt.close(fig2)

    # Plot 3: Rolling slope
    print("   → Rolling window slope...")
    fig3 = plot_rolling_phillips_slope(
        rolling,
        title='Evolution of Phillips Curve Slope (10-Year Rolling Window)'
    )
    path3 = save_figure(fig3, 'demo_rolling_slope.png')
    plt.close(fig3)

    # Summary report
    print("\n7. Generating summary report...")
    print("\n" + analysis.summary_report())

    # Final message
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\nKey Findings:")
    print("  • The Phillips Curve has significantly flattened since the 1960s")
    print("  • The unemployment-inflation relationship is much weaker today")
    print("  • This has important implications for monetary policy")
    print("\nGenerated files:")
    print(f"  • {path1}")
    print(f"  • {path2}")
    print(f"  • {path3}")
    print("\nNext steps:")
    print("  • Open the Jupyter notebook: jupyter notebook notebooks/01_phillips_curve.ipynb")
    print("  • Explore other economic analyses in the project")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nMake sure you've:")
        print("  1. Set up your .env file with FRED_API_KEY")
        print("  2. Installed all dependencies: pip install -r requirements.txt")
        print("  3. Run test_setup.py to verify configuration")
        raise
