"""
Phillips Curve Analysis Dashboard Page
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.data.data_loader import EconomicDataLoader
from src.analysis.phillips_curve import PhillipsCurveAnalysis
import config

st.set_page_config(page_title="Phillips Curve Analysis", page_icon="📈", layout="wide")

# Header
st.title("📈 Phillips Curve Analysis")
st.markdown("### Exploring the Unemployment-Inflation Relationship")

# Sidebar controls
with st.sidebar:
    st.markdown("## Settings")

    start_year = st.slider(
        "Start Year",
        min_value=1960,
        max_value=2020,
        value=1960,
        step=1
    )

    end_year = st.slider(
        "End Year",
        min_value=start_year + 1,
        max_value=2024,
        value=2024,
        step=1
    )

    inflation_measure = st.selectbox(
        "Inflation Measure",
        options=["core_inflation", "cpi_inflation", "pce_inflation"],
        format_func=lambda x: {
            "core_inflation": "Core CPI (ex food & energy)",
            "cpi_inflation": "CPI (all items)",
            "pce_inflation": "PCE Inflation"
        }[x]
    )

    rolling_window = st.slider(
        "Rolling Window (years)",
        min_value=5,
        max_value=15,
        value=10,
        step=1
    )

    st.markdown("---")
    st.info("Adjust parameters above to customize the analysis.")

# Load data
@st.cache_data(show_spinner=False)
def load_phillips_data(start, end):
    loader = EconomicDataLoader()
    data = loader.load_phillips_curve_data(
        start_date=f"{start}-01-01",
        end_date=f"{end}-12-31"
    )
    return data

with st.spinner("Loading economic data from FRED..."):
    try:
        phillips_data = load_phillips_data(start_year, end_year)
        st.success(f"✓ Loaded {len(phillips_data):,} observations from {phillips_data.index[0].strftime('%Y-%m')} to {phillips_data.index[-1].strftime('%Y-%m')}")
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.stop()

# Initialize analysis
analysis = PhillipsCurveAnalysis(phillips_data)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Time Series",
    "🔄 Phillips Curve by Period",
    "📈 Rolling Analysis",
    "📉 Statistical Summary"
])

# Tab 1: Time Series
with tab1:
    st.markdown("### Unemployment and Inflation Over Time")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=phillips_data.index,
        y=phillips_data['unemployment_rate'],
        name='Unemployment Rate',
        line=dict(color='#1f77b4', width=2),
        yaxis='y'
    ))

    fig.add_trace(go.Scatter(
        x=phillips_data.index,
        y=phillips_data[inflation_measure],
        name=inflation_measure.replace('_', ' ').title(),
        line=dict(color='#ff7f0e', width=2),
        yaxis='y2'
    ))

    fig.update_layout(
        title="Unemployment and Inflation Time Series",
        xaxis=dict(title="Date"),
        yaxis=dict(
            title="Unemployment Rate (%)",
            side='left',
            showgrid=False
        ),
        yaxis2=dict(
            title="Inflation Rate (% YoY)",
            side='right',
            overlaying='y',
            showgrid=False
        ),
        hovermode='x unified',
        height=500,
        legend=dict(x=0.01, y=0.99)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Summary statistics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Avg Unemployment",
            f"{phillips_data['unemployment_rate'].mean():.1f}%",
            help="Mean unemployment rate over selected period"
        )

    with col2:
        st.metric(
            f"Avg {inflation_measure.split('_')[0].upper()}",
            f"{phillips_data[inflation_measure].mean():.1f}%",
            help=f"Mean {inflation_measure} over selected period"
        )

    with col3:
        recent_unemp = phillips_data['unemployment_rate'].iloc[-1]
        st.metric(
            "Current Unemployment",
            f"{recent_unemp:.1f}%",
            help="Most recent unemployment rate in dataset"
        )

    with col4:
        recent_infl = phillips_data[inflation_measure].iloc[-1]
        st.metric(
            "Current Inflation",
            f"{recent_infl:.1f}%",
            help=f"Most recent {inflation_measure} in dataset"
        )

# Tab 2: Phillips Curve by Period
with tab2:
    st.markdown("### Phillips Curve Scatter Plot by Time Period")

    # Compare periods
    comparison = analysis.compare_periods(inflation_measure=inflation_measure)

    # Create scatter plot with periods
    fig = go.Figure()

    colors = px.colors.qualitative.Set2
    periods = config.PHILLIPS_CURVE_PERIODS

    for idx, (period_name, (start, end)) in enumerate(periods.items()):
        period_data = phillips_data[start:end]

        if len(period_data) > 0:
            fig.add_trace(go.Scatter(
                x=period_data['unemployment_rate'],
                y=period_data[inflation_measure],
                mode='markers',
                name=period_name,
                marker=dict(
                    size=6,
                    color=colors[idx % len(colors)],
                    opacity=0.6,
                    line=dict(width=0.5, color='white')
                ),
                hovertemplate=(
                    f"<b>{period_name}</b><br>" +
                    "Unemployment: %{x:.1f}%<br>" +
                    "Inflation: %{y:.1f}%<br>" +
                    "<extra></extra>"
                )
            ))

    fig.update_layout(
        title="Phillips Curve by Time Period",
        xaxis_title="Unemployment Rate (%)",
        yaxis_title=f"{inflation_measure.replace('_', ' ').title()} (%)",
        hovermode='closest',
        height=600,
        showlegend=True,
        legend=dict(x=0.01, y=0.99)
    )

    st.plotly_chart(fig, use_container_width=True)

    # Period comparison table
    st.markdown("### Period Comparison Statistics")
    st.dataframe(
        comparison[[
            'period', 'slope', 'r_squared', 'correlation',
            'avg_unemployment', 'avg_inflation'
        ]].style.format({
            'slope': '{:.4f}',
            'r_squared': '{:.3f}',
            'correlation': '{:.3f}',
            'avg_unemployment': '{:.2f}%',
            'avg_inflation': '{:.2f}%'
        }),
        use_container_width=True
    )

    # Slope comparison chart
    st.markdown("### Slope Evolution")

    fig_slopes = go.Figure()

    fig_slopes.add_trace(go.Bar(
        x=comparison['period'],
        y=comparison['slope'],
        marker_color=['#d62728' if s > 0 else '#2ca02c' for s in comparison['slope']],
        text=comparison['slope'].apply(lambda x: f"{x:.3f}"),
        textposition='outside',
        hovertemplate="Period: %{x}<br>Slope: %{y:.4f}<extra></extra>"
    ))

    fig_slopes.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)

    fig_slopes.update_layout(
        title="Phillips Curve Slope by Period",
        xaxis_title="Time Period",
        yaxis_title="Regression Slope",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig_slopes, use_container_width=True)

# Tab 3: Rolling Analysis
with tab3:
    st.markdown(f"### Rolling {rolling_window}-Year Phillips Curve Slope")

    with st.spinner("Running rolling regression analysis..."):
        rolling_results = analysis.rolling_analysis(
            window_years=rolling_window,
            inflation_measure=inflation_measure
        )

    fig_rolling = go.Figure()

    fig_rolling.add_trace(go.Scatter(
        x=rolling_results.index,
        y=rolling_results['slope'],
        mode='lines',
        name='Rolling Slope',
        line=dict(color='#1f77b4', width=2),
        fill='tonexty',
        hovertemplate="Date: %{x}<br>Slope: %{y:.4f}<extra></extra>"
    ))

    fig_rolling.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.5)

    # Shade positive/negative areas
    fig_rolling.add_trace(go.Scatter(
        x=rolling_results.index,
        y=[0] * len(rolling_results),
        mode='lines',
        line=dict(width=0),
        showlegend=False,
        hoverinfo='skip'
    ))

    fig_rolling.update_layout(
        title=f"Rolling {rolling_window}-Year Phillips Curve Slope",
        xaxis_title="Date",
        yaxis_title="Regression Slope",
        hovermode='x unified',
        height=500
    )

    st.plotly_chart(fig_rolling, use_container_width=True)

    st.markdown("### Interpretation")
    st.info("""
    - **Negative slope** (below zero): Traditional Phillips Curve - higher unemployment → lower inflation
    - **Positive slope** (above zero): Inverse relationship (e.g., stagflation periods)
    - **Slope near zero**: Flat Phillips Curve - weak unemployment-inflation relationship

    The chart shows how the strength and direction of the relationship has evolved over time.
    """)

    # Rolling R-squared
    st.markdown("### Model Fit Over Time")

    fig_r2 = go.Figure()

    fig_r2.add_trace(go.Scatter(
        x=rolling_results.index,
        y=rolling_results['r_squared'],
        mode='lines',
        line=dict(color='#2ca02c', width=2),
        fill='tozeroy',
        hovertemplate="Date: %{x}<br>R²: %{y:.3f}<extra></extra>"
    ))

    fig_r2.update_layout(
        title=f"Rolling {rolling_window}-Year R² (Model Fit)",
        xaxis_title="Date",
        yaxis_title="R² Value",
        hovermode='x unified',
        height=400
    )

    st.plotly_chart(fig_r2, use_container_width=True)

# Tab 4: Statistical Summary
with tab4:
    st.markdown("### Statistical Test for Flattening")

    col1, col2 = st.columns(2)

    with col1:
        early_start = st.number_input("Early Period Start", min_value=1960, max_value=2020, value=1960)
        early_end = st.number_input("Early Period End", min_value=early_start+1, max_value=2023, value=1989)

    with col2:
        late_start = st.number_input("Late Period Start", min_value=early_end+1, max_value=2023, value=2010)
        late_end = st.number_input("Late Period End", min_value=late_start+1, max_value=2024, value=2024)

    if st.button("Run Flattening Test", type="primary"):
        with st.spinner("Running statistical test..."):
            flattening_test = analysis.test_flattening(
                early_period=(f"{early_start}-01-01", f"{early_end}-12-31"),
                late_period=(f"{late_start}-01-01", f"{late_end}-12-31"),
                inflation_measure=inflation_measure
            )

        st.markdown("### Results")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                f"Early Period Slope ({early_start}-{early_end})",
                f"{flattening_test['early_slope']:.4f}"
            )

        with col2:
            st.metric(
                f"Late Period Slope ({late_start}-{late_end})",
                f"{flattening_test['late_slope']:.4f}"
            )

        with col3:
            st.metric(
                "Slope Change",
                f"{flattening_test['slope_difference']:.4f}",
                delta=f"{flattening_test['percentage_change']:.1f}%"
            )

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "T-Statistic",
                f"{flattening_test['t_statistic']:.3f}"
            )

        with col2:
            st.metric(
                "P-Value",
                f"{flattening_test['p_value']:.6f}",
                delta="Significant" if flattening_test['p_value'] < 0.05 else "Not Significant"
            )

        if flattening_test['significant_flattening']:
            st.success("✓ Significant flattening detected!")
        else:
            st.info("Flattening not statistically significant at α=0.05")

        st.markdown("### Interpretation")
        st.write(flattening_test['interpretation'])

    # Overall summary
    st.markdown("---")
    st.markdown("### Overall Analysis Summary")

    summary_text = analysis.summary_report()
    st.text(summary_text)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Data from Federal Reserve Economic Data (FRED) • Analysis updates automatically</p>
</div>
""", unsafe_allow_html=True)
