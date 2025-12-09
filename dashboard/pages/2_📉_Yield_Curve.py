"""
Yield Curve & Recession Prediction Dashboard Page
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from src.data.data_loader import EconomicDataLoader
from src.analysis.yield_curve import YieldCurveAnalysis

st.set_page_config(page_title="Yield Curve Analysis", page_icon="📉", layout="wide")

# Header
st.title("📉 Yield Curve & Recession Prediction")
st.markdown("### Using Treasury Spreads to Forecast Economic Downturns")

# Sidebar controls
with st.sidebar:
    st.markdown("## Settings")

    start_year = st.slider(
        "Start Year",
        min_value=1976,
        max_value=2020,
        value=1976,
        step=1
    )

    end_year = st.slider(
        "End Year",
        min_value=start_year + 1,
        max_value=2024,
        value=2024,
        step=1
    )

    spread_measure = st.selectbox(
        "Spread Measure",
        options=["spread_10y_2y", "spread_10y_3m"],
        format_func=lambda x: {
            "spread_10y_2y": "10Y - 2Y Treasury Spread",
            "spread_10y_3m": "10Y - 3M Treasury Spread"
        }[x]
    )

    st.markdown("---")
    st.info("The yield curve inverts when spreads go negative, signaling potential recession.")

# Load data
@st.cache_data(show_spinner=False)
def load_yield_data(start, end):
    loader = EconomicDataLoader()
    data = loader.load_yield_curve_data(
        start_date=f"{start}-01-01",
        end_date=f"{end}-12-31"
    )
    return data

with st.spinner("Loading yield curve data from FRED..."):
    try:
        yield_data = load_yield_data(start_year, end_year)
        st.success(f"✓ Loaded {len(yield_data):,} observations")
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.stop()

# Initialize analysis
analysis = YieldCurveAnalysis(yield_data)

# Current status at top
st.markdown("## 🎯 Current Status")

current_status = analysis.current_status(spread_col=spread_measure)

col1, col2, col3, col4 = st.columns(4)

with col1:
    spread_val = current_status['current_spread']
    st.metric(
        "Current Spread",
        f"{spread_val:.2f}%",
        delta="Inverted" if spread_val < 0 else "Normal",
        delta_color="inverse"
    )

with col2:
    st.metric(
        "30-Day Average",
        f"{current_status['avg_30d']:.2f}%"
    )

with col3:
    st.metric(
        "Historical Average",
        f"{current_status['historical_avg']:.2f}%"
    )

with col4:
    st.metric(
        "Percentile",
        f"{current_status['current_percentile']:.0f}th"
    )

# Status interpretation
if current_status['is_inverted']:
    st.error(f"⚠️ **YIELD CURVE INVERTED** - Recession risk elevated")
else:
    st.success(f"✓ **YIELD CURVE POSITIVE** - Normal conditions")

with st.expander("📊 Detailed Interpretation"):
    st.write(current_status['interpretation'])

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Historical Spreads",
    "🔍 Inversion Analysis",
    "🎯 Prediction Performance",
    "⏱️ Recession Timing"
])

# Tab 1: Historical Spreads
with tab1:
    st.markdown("### Treasury Spreads with Recession Periods")

    fig = go.Figure()

    # Plot spread
    fig.add_trace(go.Scatter(
        x=yield_data.index,
        y=yield_data[spread_measure],
        mode='lines',
        name='Yield Spread',
        line=dict(color='#1f77b4', width=2),
        fill='tozeroy',
        hovertemplate="Date: %{x}<br>Spread: %{y:.2f}%<extra></extra>"
    ))

    # Zero line
    fig.add_hline(y=0, line_dash="dash", line_color="red", line_width=2, opacity=0.7)

    # Shade recession periods
    if 'recession' in yield_data.columns:
        rec_start = (yield_data['recession'] == 1) & (yield_data['recession'].shift(1, fill_value=0) == 0)
        rec_end = (yield_data['recession'] == 1) & (yield_data['recession'].shift(-1, fill_value=0) == 0)

        starts = yield_data[rec_start].index
        ends = yield_data[rec_end].index

        for start, end in zip(starts, ends):
            fig.add_vrect(
                x0=start, x1=end,
                fillcolor="gray", opacity=0.3,
                layer="below", line_width=0,
                annotation_text="Recession" if start == starts[0] else "",
                annotation_position="top left"
            )

    fig.update_layout(
        title=f"{spread_measure.replace('_', ' ').title()} and Recessions",
        xaxis_title="Date",
        yaxis_title="Spread (%)",
        hovermode='x unified',
        height=600,
        showlegend=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Key Observation")
    st.info("""
    Notice how yield curve inversions (spread below zero) consistently precede the gray
    recession bars. This makes the yield curve one of the most reliable recession indicators.
    """)

    # Individual rates
    st.markdown("### Individual Treasury Rates")

    fig_rates = go.Figure()

    fig_rates.add_trace(go.Scatter(
        x=yield_data.index,
        y=yield_data['treasury_10y'],
        name='10-Year',
        line=dict(width=2)
    ))

    fig_rates.add_trace(go.Scatter(
        x=yield_data.index,
        y=yield_data['treasury_2y'],
        name='2-Year',
        line=dict(width=2)
    ))

    if 'treasury_3m' in yield_data.columns:
        fig_rates.add_trace(go.Scatter(
            x=yield_data.index,
            y=yield_data['treasury_3m'],
            name='3-Month',
            line=dict(width=2)
        ))

    fig_rates.update_layout(
        title="Treasury Rates Over Time",
        xaxis_title="Date",
        yaxis_title="Interest Rate (%)",
        hovermode='x unified',
        height=400
    )

    st.plotly_chart(fig_rates, use_container_width=True)

# Tab 2: Inversion Analysis
with tab2:
    st.markdown("### Historical Inversions")

    inversions = analysis.identify_inversions(spread_col=spread_measure)

    if len(inversions) > 0:
        st.success(f"Found {len(inversions)} inversion periods")

        # Display inversion table
        st.dataframe(
            inversions.style.format({
                'duration_days': '{:.0f}',
                'min_spread': '{:.3f}%',
                'avg_spread': '{:.3f}%',
                'max_depth': '{:.3f}%'
            }),
            use_container_width=True
        )

        # Inversion statistics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Average Duration",
                f"{inversions['duration_days'].mean():.0f} days",
                help=f"{inversions['duration_days'].mean()/30:.1f} months"
            )

        with col2:
            st.metric(
                "Average Depth",
                f"{inversions['avg_spread'].mean():.2f}%"
            )

        with col3:
            st.metric(
                "Maximum Depth",
                f"{inversions['min_spread'].min():.2f}%"
            )

        # Inversion duration chart
        st.markdown("### Inversion Duration by Period")

        fig_dur = go.Figure()

        fig_dur.add_trace(go.Bar(
            x=[f"{row['start_date'].strftime('%Y-%m')}" for _, row in inversions.iterrows()],
            y=inversions['duration_days'] / 30,  # Convert to months
            marker_color='#d62728',
            text=[f"{d/30:.1f}m" for d in inversions['duration_days']],
            textposition='outside',
            hovertemplate="Start: %{x}<br>Duration: %{y:.1f} months<extra></extra>"
        ))

        fig_dur.update_layout(
            title="Duration of Each Inversion Period (Months)",
            xaxis_title="Inversion Start Date",
            yaxis_title="Duration (Months)",
            height=400
        )

        st.plotly_chart(fig_dur, use_container_width=True)

    else:
        st.warning("No inversions detected in the selected time period.")

# Tab 3: Prediction Performance
with tab3:
    st.markdown("### Recession Prediction Accuracy")

    lead_times = [6, 12, 18, 24]
    prediction_results = []

    with st.spinner("Calculating prediction metrics..."):
        for lead in lead_times:
            result = analysis.predict_recessions(
                spread_col=spread_measure,
                lead_months=lead
            )
            prediction_results.append(result)

    prediction_df = pd.concat(prediction_results, ignore_index=True)

    # Display metrics table
    st.dataframe(
        prediction_df[[
            'lead_months', 'accuracy', 'precision', 'recall', 'f1_score',
            'true_positives', 'false_positives'
        ]].style.format({
            'accuracy': '{:.1%}',
            'precision': '{:.1%}',
            'recall': '{:.1%}',
            'f1_score': '{:.3f}'
        }),
        use_container_width=True
    )

    # Visualize metrics
    st.markdown("### Performance by Lead Time")

    fig_perf = go.Figure()

    fig_perf.add_trace(go.Scatter(
        x=prediction_df['lead_months'],
        y=prediction_df['accuracy'],
        mode='lines+markers',
        name='Accuracy',
        line=dict(width=3)
    ))

    fig_perf.add_trace(go.Scatter(
        x=prediction_df['lead_months'],
        y=prediction_df['precision'],
        mode='lines+markers',
        name='Precision',
        line=dict(width=3)
    ))

    fig_perf.add_trace(go.Scatter(
        x=prediction_df['lead_months'],
        y=prediction_df['recall'],
        mode='lines+markers',
        name='Recall',
        line=dict(width=3)
    ))

    fig_perf.update_layout(
        title="Prediction Performance Metrics",
        xaxis_title="Lead Time (Months)",
        yaxis_title="Score",
        hovermode='x unified',
        height=500,
        yaxis_range=[0, 1]
    )

    st.plotly_chart(fig_perf, use_container_width=True)

    st.markdown("### Metrics Explained")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **Accuracy**: Overall prediction correctness

        **Precision**: When we predict recession, how often are we right?
        """)

    with col2:
        st.markdown("""
        **Recall**: Of all actual recessions, how many did we predict?

        **F1 Score**: Harmonic mean of precision and recall
        """)

# Tab 4: Recession Timing
with tab4:
    st.markdown("### Inversion-to-Recession Lead Times")

    timing = analysis.analyze_recession_timing(spread_col=spread_measure)

    if len(timing) > 0:
        st.dataframe(
            timing.style.format({
                'lead_time_months_first': '{:.1f}',
                'lead_time_months_last': '{:.1f}',
                'max_inversion_depth': '{:.3f}%'
            }),
            use_container_width=True
        )

        # Filter valid timing data
        valid_timing = timing[timing['lead_time_months_first'].notna()]

        if len(valid_timing) > 0:
            # Lead time chart
            fig_lead = go.Figure()

            recessions = [row['recession_start'].strftime('%Y') for _, row in valid_timing.iterrows()]

            fig_lead.add_trace(go.Bar(
                x=recessions,
                y=valid_timing['lead_time_months_first'],
                marker_color='steelblue',
                text=[f"{x:.1f}" for x in valid_timing['lead_time_months_first']],
                textposition='outside',
                name='Lead Time'
            ))

            avg_lead = valid_timing['lead_time_months_first'].mean()
            fig_lead.add_hline(
                y=avg_lead,
                line_dash="dash",
                line_color="red",
                line_width=2,
                annotation_text=f"Average: {avg_lead:.1f} months"
            )

            fig_lead.update_layout(
                title="Lead Time from First Inversion to Recession",
                xaxis_title="Recession Year",
                yaxis_title="Lead Time (Months)",
                height=500
            )

            st.plotly_chart(fig_lead, use_container_width=True)

            # Summary statistics
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Average Lead Time",
                    f"{avg_lead:.1f} months"
                )

            with col2:
                st.metric(
                    "Minimum Lead Time",
                    f"{valid_timing['lead_time_months_first'].min():.1f} months"
                )

            with col3:
                st.metric(
                    "Maximum Lead Time",
                    f"{valid_timing['lead_time_months_first'].max():.1f} months"
                )

            st.info(f"""
            On average, yield curve inversions occur **{avg_lead:.1f} months** before recessions begin.
            This provides policymakers and investors with a valuable early warning signal.
            """)
        else:
            st.warning("No valid timing data available for the selected period.")
    else:
        st.warning("No recession timing data available.")

# Summary report
st.markdown("---")
st.markdown("## 📊 Summary Report")

with st.expander("View Full Analysis Summary"):
    summary = analysis.summary_report()
    st.text(summary)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Data from FRED • Yield curve analysis updates automatically with latest data</p>
</div>
""", unsafe_allow_html=True)
