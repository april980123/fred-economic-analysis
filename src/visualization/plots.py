"""
Visualization utilities for economic analysis.

Provides reusable plotting functions with consistent styling.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import config

# Set default style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


def plot_phillips_curve(
    data: pd.DataFrame,
    unemployment_col: str = 'unemployment_rate',
    inflation_col: str = 'core_inflation',
    title: Optional[str] = None,
    show_regression: bool = True,
    ax: Optional[plt.Axes] = None
) -> plt.Axes:
    """
    Plot basic Phillips Curve scatter plot.

    Args:
        data: DataFrame with unemployment and inflation
        unemployment_col: Name of unemployment column
        inflation_col: Name of inflation column
        title: Plot title
        show_regression: Whether to show regression line
        ax: Matplotlib axes (creates new if None)

    Returns:
        Matplotlib axes object
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=config.FIGURE_SIZE)

    # Create scatter plot
    ax.scatter(
        data[unemployment_col],
        data[inflation_col],
        alpha=0.6,
        s=50,
        edgecolors='black',
        linewidth=0.5
    )

    # Add regression line if requested
    if show_regression:
        from src.analysis.statistical_utils import simple_ols_regression

        try:
            reg = simple_ols_regression(
                data[unemployment_col],
                data[inflation_col]
            )

            x_range = np.linspace(
                data[unemployment_col].min(),
                data[unemployment_col].max(),
                100
            )
            y_pred = reg['intercept'] + reg['slope'] * x_range

            ax.plot(
                x_range,
                y_pred,
                'r--',
                linewidth=2,
                label=f"Slope: {reg['slope']:.3f} (R²={reg['r_squared']:.3f})"
            )
            ax.legend()
        except Exception as e:
            print(f"Could not add regression line: {e}")

    # Labels
    ax.set_xlabel('Unemployment Rate (%)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Inflation Rate (% YoY)', fontsize=12, fontweight='bold')

    if title:
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    ax.grid(True, alpha=0.3)

    return ax


def plot_phillips_curve_periods(
    data: pd.DataFrame,
    periods: Dict[str, Tuple[str, str]],
    unemployment_col: str = 'unemployment_rate',
    inflation_col: str = 'core_inflation',
    title: str = "Phillips Curve: Evolution Over Time",
    figsize: Tuple[int, int] = (14, 10)
) -> plt.Figure:
    """
    Plot Phillips Curve for multiple time periods with color coding.

    Args:
        data: DataFrame with unemployment and inflation
        periods: Dictionary mapping period names to (start, end) dates
        unemployment_col: Name of unemployment column
        inflation_col: Name of inflation column
        title: Plot title
        figsize: Figure size

    Returns:
        Matplotlib figure object
    """
    fig, ax = plt.subplots(figsize=figsize)

    colors = plt.cm.viridis(np.linspace(0, 0.9, len(periods)))

    for (period_name, (start, end)), color in zip(periods.items(), colors):
        period_data = data[start:end]

        if len(period_data) > 0:
            ax.scatter(
                period_data[unemployment_col],
                period_data[inflation_col],
                alpha=0.6,
                s=60,
                label=period_name,
                c=[color],
                edgecolors='black',
                linewidth=0.5
            )

            # Add regression line for each period
            try:
                from src.analysis.statistical_utils import simple_ols_regression

                reg = simple_ols_regression(
                    period_data[unemployment_col],
                    period_data[inflation_col]
                )

                x_range = np.linspace(
                    period_data[unemployment_col].min(),
                    period_data[unemployment_col].max(),
                    50
                )
                y_pred = reg['intercept'] + reg['slope'] * x_range

                ax.plot(x_range, y_pred, '--', color=color, linewidth=2, alpha=0.8)
            except:
                pass

    ax.set_xlabel('Unemployment Rate (%)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Inflation Rate (% YoY)', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best', fontsize=10)
    ax.grid(True, alpha=0.3)

    return fig


def plot_rolling_phillips_slope(
    rolling_results: pd.DataFrame,
    title: str = "Rolling Phillips Curve Slope",
    window_label: str = "10-year window",
    figsize: Tuple[int, int] = (14, 6)
) -> plt.Figure:
    """
    Plot the evolution of Phillips Curve slope over time.

    Args:
        rolling_results: DataFrame from rolling regression
        title: Plot title
        window_label: Label for window size
        figsize: Figure size

    Returns:
        Matplotlib figure object
    """
    fig, ax = plt.subplots(figsize=figsize)

    # Plot slope
    ax.plot(
        rolling_results.index,
        rolling_results['slope'],
        linewidth=2,
        color='darkblue',
        label=f'Phillips Curve Slope ({window_label})'
    )

    # Add zero line
    ax.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.5)

    # Fill area to show when slope is negative (expected relationship)
    ax.fill_between(
        rolling_results.index,
        rolling_results['slope'],
        0,
        where=(rolling_results['slope'] < 0),
        alpha=0.3,
        color='green',
        label='Negative slope (traditional Phillips Curve)'
    )

    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Slope Coefficient', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)

    # Rotate x-axis labels
    plt.xticks(rotation=45)
    plt.tight_layout()

    return fig


def plot_period_comparison_bar(
    comparison_df: pd.DataFrame,
    metric: str = 'slope',
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (12, 6)
) -> plt.Figure:
    """
    Create bar chart comparing a metric across periods.

    Args:
        comparison_df: DataFrame from compare_periods()
        metric: Column name to plot ('slope', 'r_squared', 'correlation')
        title: Plot title
        figsize: Figure size

    Returns:
        Matplotlib figure object
    """
    fig, ax = plt.subplots(figsize=figsize)

    # Create bar plot
    bars = ax.bar(
        comparison_df['period'],
        comparison_df[metric],
        color=plt.cm.viridis(np.linspace(0, 0.9, len(comparison_df))),
        edgecolor='black',
        linewidth=1.5
    )

    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.,
            height,
            f'{height:.3f}',
            ha='center',
            va='bottom',
            fontweight='bold'
        )

    # Add zero line for slope
    if metric == 'slope':
        ax.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.5)

    ax.set_ylabel(metric.replace('_', ' ').title(), fontsize=12, fontweight='bold')
    ax.set_xlabel('Time Period', fontsize=12, fontweight='bold')

    if title is None:
        title = f"Phillips Curve {metric.replace('_', ' ').title()} by Period"
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

    ax.grid(True, alpha=0.3, axis='y')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    return fig


def plot_time_series_dual(
    data: pd.DataFrame,
    col1: str,
    col2: str,
    label1: Optional[str] = None,
    label2: Optional[str] = None,
    title: str = "Economic Time Series",
    figsize: Tuple[int, int] = (14, 6)
) -> plt.Figure:
    """
    Plot two time series on the same chart with dual y-axes.

    Args:
        data: DataFrame with time series data
        col1: First column name
        col2: Second column name
        label1: Label for first series
        label2: Label for second series
        title: Plot title
        figsize: Figure size

    Returns:
        Matplotlib figure object
    """
    fig, ax1 = plt.subplots(figsize=figsize)

    # First axis
    color1 = 'tab:blue'
    ax1.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax1.set_ylabel(label1 or col1, color=color1, fontsize=12, fontweight='bold')
    ax1.plot(data.index, data[col1], color=color1, linewidth=2, label=label1 or col1)
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.grid(True, alpha=0.3)

    # Second axis
    ax2 = ax1.twinx()
    color2 = 'tab:red'
    ax2.set_ylabel(label2 or col2, color=color2, fontsize=12, fontweight='bold')
    ax2.plot(data.index, data[col2], color=color2, linewidth=2, label=label2 or col2)
    ax2.tick_params(axis='y', labelcolor=color2)

    # Title
    ax1.set_title(title, fontsize=14, fontweight='bold', pad=20)

    # Legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='best')

    plt.tight_layout()
    return fig


def plot_regression_diagnostics(
    regression_results: Dict,
    figsize: Tuple[int, int] = (14, 10)
) -> plt.Figure:
    """
    Create diagnostic plots for regression analysis.

    Args:
        regression_results: Dictionary from simple_ols_regression()
        figsize: Figure size

    Returns:
        Matplotlib figure object with 4 subplots
    """
    fig, axes = plt.subplots(2, 2, figsize=figsize)

    residuals = regression_results['residuals']
    fitted = regression_results['fitted_values']

    # 1. Residuals vs Fitted
    axes[0, 0].scatter(fitted, residuals, alpha=0.6)
    axes[0, 0].axhline(y=0, color='r', linestyle='--')
    axes[0, 0].set_xlabel('Fitted Values')
    axes[0, 0].set_ylabel('Residuals')
    axes[0, 0].set_title('Residuals vs Fitted')
    axes[0, 0].grid(True, alpha=0.3)

    # 2. Q-Q Plot
    from scipy import stats
    stats.probplot(residuals, dist="norm", plot=axes[0, 1])
    axes[0, 1].set_title('Normal Q-Q Plot')
    axes[0, 1].grid(True, alpha=0.3)

    # 3. Scale-Location
    standardized_resid = residuals / residuals.std()
    axes[1, 0].scatter(fitted, np.sqrt(np.abs(standardized_resid)), alpha=0.6)
    axes[1, 0].set_xlabel('Fitted Values')
    axes[1, 0].set_ylabel('√|Standardized Residuals|')
    axes[1, 0].set_title('Scale-Location')
    axes[1, 0].grid(True, alpha=0.3)

    # 4. Residuals Histogram
    axes[1, 1].hist(residuals, bins=30, edgecolor='black', alpha=0.7)
    axes[1, 1].set_xlabel('Residuals')
    axes[1, 1].set_ylabel('Frequency')
    axes[1, 1].set_title('Residuals Distribution')
    axes[1, 1].grid(True, alpha=0.3, axis='y')

    plt.tight_layout()
    return fig


def save_figure(
    fig: plt.Figure,
    filename: str,
    dpi: int = 300,
    bbox_inches: str = 'tight'
) -> str:
    """
    Save figure to outputs directory.

    Args:
        fig: Matplotlib figure
        filename: Output filename (without path)
        dpi: Resolution
        bbox_inches: Bounding box setting

    Returns:
        Full path to saved file
    """
    output_path = config.FIGURES_DIR / filename
    fig.savefig(output_path, dpi=dpi, bbox_inches=bbox_inches)
    print(f"Figure saved to: {output_path}")
    return str(output_path)
