"""
Interactive Q&A Page for Phillips Curve and Yield Curve Analysis
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

import pandas as pd
import plotly.graph_objects as go
from src.data.data_loader import EconomicDataLoader
from src.analysis.phillips_curve import PhillipsCurveAnalysis
from src.analysis.yield_curve import YieldCurveAnalysis
import config

st.set_page_config(page_title="Ask Questions", page_icon="💬", layout="wide")

# Header
st.title("💬 Ask Questions About Economic Data")
st.markdown("### Get Insights from Phillips Curve and Yield Curve Analysis")

# Load data once
@st.cache_data(show_spinner=False)
def load_all_data():
    loader = EconomicDataLoader()

    phillips_data = loader.load_phillips_curve_data(
        start_date="1960-01-01",
        end_date="2024-12-31"
    )

    yield_data = loader.load_yield_curve_data(
        start_date="1976-01-01",
        end_date="2024-12-31"
    )

    return phillips_data, yield_data

with st.spinner("Loading economic data..."):
    phillips_data, yield_data = load_all_data()
    pc_analysis = PhillipsCurveAnalysis(phillips_data)
    yc_analysis = YieldCurveAnalysis(yield_data)

# Sidebar with example questions
with st.sidebar:
    st.markdown("## 💡 Example Questions")

    st.markdown("### Phillips Curve")
    example_pc_questions = [
        "What is the current unemployment rate?",
        "Has the Phillips Curve flattened over time?",
        "What was the correlation between unemployment and inflation in the 2010s?",
        "What's the average inflation rate in the data?",
        "Compare the Phillips Curve slope between 1960s and 2010s",
        "Show me the rolling analysis for the Phillips Curve"
    ]

    for q in example_pc_questions:
        if st.button(q, key=f"pc_{q[:20]}", use_container_width=True):
            st.session_state['user_question'] = q

    st.markdown("---")
    st.markdown("### Yield Curve")
    example_yc_questions = [
        "Is the yield curve currently inverted?",
        "How many times has the yield curve inverted?",
        "What's the average lead time before recessions?",
        "What is the current 10Y-2Y spread?",
        "How accurate is the yield curve at predicting recessions?",
        "When was the last yield curve inversion?"
    ]

    for q in example_yc_questions:
        if st.button(q, key=f"yc_{q[:20]}", use_container_width=True):
            st.session_state['user_question'] = q

# Main question input
st.markdown("## 🔍 Ask Your Question")

if 'user_question' not in st.session_state:
    st.session_state['user_question'] = ""

user_question = st.text_input(
    "Type your question about the Phillips Curve or Yield Curve:",
    value=st.session_state['user_question'],
    placeholder="e.g., What is the current unemployment rate? Is the yield curve inverted?",
    key="question_input"
)

if st.button("🔍 Get Answer", type="primary", use_container_width=True):
    if user_question:
        st.markdown("---")
        st.markdown("## 📊 Answer")

        question_lower = user_question.lower()

        # Phillips Curve Questions
        if any(word in question_lower for word in ['unemployment', 'inflation', 'phillips']):
            st.markdown("### 📈 Phillips Curve Analysis")

            # Current unemployment rate
            if 'current' in question_lower and 'unemployment' in question_lower:
                current_unemp = phillips_data['unemployment_rate'].iloc[-1]
                date = phillips_data.index[-1]
                st.success(f"**Current Unemployment Rate**: {current_unemp:.1f}% (as of {date.strftime('%B %Y')})")

                # Show trend
                recent_data = phillips_data.tail(12)
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=recent_data.index,
                    y=recent_data['unemployment_rate'],
                    mode='lines+markers',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.update_layout(
                    title="Unemployment Rate - Last 12 Months",
                    xaxis_title="Date",
                    yaxis_title="Unemployment Rate (%)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            # Current inflation
            elif 'current' in question_lower and 'inflation' in question_lower:
                current_infl = phillips_data['core_inflation'].iloc[-1]
                date = phillips_data.index[-1]
                st.success(f"**Current Core Inflation**: {current_infl:.1f}% (as of {date.strftime('%B %Y')})")

                recent_data = phillips_data.tail(12)
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=recent_data.index,
                    y=recent_data['core_inflation'],
                    mode='lines+markers',
                    line=dict(color='#ff7f0e', width=2)
                ))
                fig.update_layout(
                    title="Core Inflation - Last 12 Months",
                    xaxis_title="Date",
                    yaxis_title="Inflation Rate (% YoY)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            # Flattening question
            elif 'flatten' in question_lower or 'flat' in question_lower:
                comparison = pc_analysis.compare_periods(inflation_measure='core_inflation')

                st.markdown("**Yes, the Phillips Curve has significantly flattened over time.**")

                st.markdown("#### Evidence:")
                st.write(f"- **Pre-1990**: Slope = {comparison.iloc[0]['slope']:.4f}")
                st.write(f"- **1990s**: Slope = {comparison.iloc[1]['slope']:.4f}")
                st.write(f"- **2000s**: Slope = {comparison.iloc[2]['slope']:.4f}")
                st.write(f"- **2010s**: Slope = {comparison.iloc[3]['slope']:.4f}")

                # Show slope comparison chart
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=comparison['period'],
                    y=comparison['slope'],
                    marker_color=['#d62728' if s > 0 else '#2ca02c' for s in comparison['slope']],
                    text=comparison['slope'].apply(lambda x: f"{x:.3f}"),
                    textposition='outside'
                ))
                fig.add_hline(y=0, line_dash="dash", line_color="gray")
                fig.update_layout(
                    title="Phillips Curve Slope Evolution",
                    xaxis_title="Period",
                    yaxis_title="Regression Slope",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

                st.info("""
                **What this means**: The relationship between unemployment and inflation has weakened
                significantly. In recent decades, changes in unemployment have much less impact on
                inflation than they did historically.
                """)

            # Correlation question
            elif 'correlation' in question_lower:
                comparison = pc_analysis.compare_periods(inflation_measure='core_inflation')

                st.markdown("#### Correlation Between Unemployment and Inflation by Period:")

                for _, row in comparison.iterrows():
                    st.write(f"**{row['period']}**: {row['correlation']:.3f}")

                # Visualize
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=comparison['period'],
                    y=comparison['correlation'],
                    mode='lines+markers',
                    line=dict(width=3),
                    marker=dict(size=10)
                ))
                fig.update_layout(
                    title="Correlation Between Unemployment and Inflation",
                    xaxis_title="Period",
                    yaxis_title="Correlation Coefficient",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            # Average inflation
            elif 'average' in question_lower and 'inflation' in question_lower:
                avg_infl = phillips_data['core_inflation'].mean()
                st.success(f"**Average Core Inflation (1961-2024)**: {avg_infl:.2f}%")

                st.markdown("#### By Decade:")
                for period_name, (start, end) in config.PHILLIPS_CURVE_PERIODS.items():
                    period_data = phillips_data[start:end]
                    if len(period_data) > 0:
                        avg = period_data['core_inflation'].mean()
                        st.write(f"- **{period_name}**: {avg:.2f}%")

            # Compare periods
            elif 'compare' in question_lower and any(d in question_lower for d in ['1960', '1970', '1980', '1990', '2000', '2010']):
                comparison = pc_analysis.compare_periods(inflation_measure='core_inflation')

                st.markdown("#### Period Comparison:")
                st.dataframe(
                    comparison[['period', 'slope', 'r_squared', 'correlation', 'avg_unemployment', 'avg_inflation']].style.format({
                        'slope': '{:.4f}',
                        'r_squared': '{:.3f}',
                        'correlation': '{:.3f}',
                        'avg_unemployment': '{:.2f}%',
                        'avg_inflation': '{:.2f}%'
                    }),
                    use_container_width=True
                )

            # Rolling analysis
            elif 'rolling' in question_lower:
                st.markdown("**Running rolling 10-year analysis...**")
                rolling = pc_analysis.rolling_analysis(window_years=10, inflation_measure='core_inflation')

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=rolling.index,
                    y=rolling['slope'],
                    mode='lines',
                    fill='tonexty',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.add_hline(y=0, line_dash="dash", line_color="red")
                fig.update_layout(
                    title="Rolling 10-Year Phillips Curve Slope",
                    xaxis_title="Date",
                    yaxis_title="Slope",
                    height=500
                )
                st.plotly_chart(fig, use_container_width=True)

                st.info("This chart shows how the Phillips Curve slope has evolved over time using a rolling 10-year window.")

            else:
                st.info("💡 Try asking about: current rates, flattening, correlations, averages, or period comparisons")

        # Yield Curve Questions
        elif any(word in question_lower for word in ['yield', 'curve', 'recession', 'spread', 'invert']):
            st.markdown("### 📉 Yield Curve Analysis")

            # Current status
            if 'current' in question_lower or 'now' in question_lower:
                status = yc_analysis.current_status(spread_col='spread_10y_2y')

                if status['is_inverted']:
                    st.error(f"⚠️ **YES, the yield curve is currently INVERTED**")
                    st.write(f"Current 10Y-2Y spread: **{status['current_spread']:.2f}%**")
                else:
                    st.success(f"✓ **NO, the yield curve is currently POSITIVE**")
                    st.write(f"Current 10Y-2Y spread: **{status['current_spread']:.2f}%**")

                st.markdown("#### Interpretation:")
                st.write(status['interpretation'])

                # Show recent spread
                recent_data = yield_data.tail(180)  # Last 6 months
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=recent_data.index,
                    y=recent_data['spread_10y_2y'],
                    mode='lines',
                    fill='tozeroy',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.add_hline(y=0, line_dash="dash", line_color="red")
                fig.update_layout(
                    title="10Y-2Y Spread - Last 6 Months",
                    xaxis_title="Date",
                    yaxis_title="Spread (%)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            # Historical inversions
            elif 'how many' in question_lower and 'invert' in question_lower:
                inversions = yc_analysis.identify_inversions(spread_col='spread_10y_2y')

                st.success(f"**The yield curve has inverted {len(inversions)} times** since 1976")

                st.markdown("#### Inversion Periods:")
                for _, inv in inversions.iterrows():
                    st.write(f"- **{inv['start_date'].strftime('%Y-%m')}** to **{inv['end_date'].strftime('%Y-%m')}** ({inv['duration_days']/30:.1f} months)")

                # Show durations
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=[inv['start_date'].strftime('%Y') for _, inv in inversions.iterrows()],
                    y=inversions['duration_days'] / 30,
                    marker_color='#d62728'
                ))
                fig.update_layout(
                    title="Duration of Historical Inversions",
                    xaxis_title="Year",
                    yaxis_title="Duration (Months)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            # Lead time
            elif 'lead time' in question_lower or 'average' in question_lower:
                timing = yc_analysis.analyze_recession_timing(spread_col='spread_10y_2y')
                valid_timing = timing[timing['lead_time_months_first'].notna()]

                if len(valid_timing) > 0:
                    avg_lead = valid_timing['lead_time_months_first'].mean()
                    st.success(f"**Average Lead Time**: {avg_lead:.1f} months ({avg_lead/12:.1f} years)")

                    st.markdown("#### Individual Lead Times:")
                    for _, row in valid_timing.iterrows():
                        st.write(f"- **{row['recession_start'].strftime('%Y')} Recession**: {row['lead_time_months_first']:.1f} months")

                    st.info(f"""
                    On average, yield curve inversions occur **{avg_lead:.1f} months** before recessions begin.
                    This gives policymakers and investors significant advance warning.
                    """)

            # Accuracy
            elif 'accura' in question_lower or 'predict' in question_lower:
                prediction = yc_analysis.predict_recessions(spread_col='spread_10y_2y', lead_months=12)

                st.markdown("#### Prediction Performance (12-month lead time):")
                st.write(f"- **Accuracy**: {prediction['accuracy'].iloc[0]:.1%}")
                st.write(f"- **Precision**: {prediction['precision'].iloc[0]:.1%}")
                st.write(f"- **Recall**: {prediction['recall'].iloc[0]:.1%}")
                st.write(f"- **F1 Score**: {prediction['f1_score'].iloc[0]:.3f}")

                st.success(f"The yield curve is **{prediction['accuracy'].iloc[0]:.1%} accurate** at predicting recessions 12 months in advance!")

            # Last inversion
            elif 'last' in question_lower and 'invert' in question_lower:
                inversions = yc_analysis.identify_inversions(spread_col='spread_10y_2y')

                if len(inversions) > 0:
                    last_inv = inversions.iloc[-1]
                    st.success(f"**Last Inversion**: {last_inv['start_date'].strftime('%B %Y')} to {last_inv['end_date'].strftime('%B %Y')}")
                    st.write(f"- **Duration**: {last_inv['duration_days']/30:.1f} months")
                    st.write(f"- **Average Depth**: {last_inv['avg_spread']:.2f}%")
                    st.write(f"- **Maximum Depth**: {last_inv['min_spread']:.2f}%")

            # Explanation questions
            elif any(phrase in question_lower for phrase in ['what does it mean', 'what is', 'explain', 'what does', 'mean when']):
                st.markdown("### 📚 Understanding Yield Curve Inversions")

                st.success("""
                **An inverted yield curve** occurs when short-term interest rates are higher than long-term rates.
                """)

                st.markdown("#### What It Means:")
                st.markdown("""
                **Normal Yield Curve:**
                - Long-term bonds (10-year) pay **higher** interest than short-term bonds (2-year)
                - Investors demand more return for lending money longer
                - 10Y-2Y spread is **positive** (e.g., +1.5%)

                **Inverted Yield Curve:**
                - Long-term bonds pay **lower** interest than short-term bonds
                - This is unusual and signals economic concerns
                - 10Y-2Y spread is **negative** (e.g., -0.5%)
                """)

                st.markdown("#### Why It Happens:")
                st.info("""
                **Three Main Reasons:**

                1. **Recession Expectations**: Investors expect the Fed to cut rates in the future due to economic weakness
                2. **Fed Tightening**: The Fed raises short-term rates aggressively to fight inflation
                3. **Flight to Safety**: Investors buy long-term bonds for safety, pushing long-term yields down
                """)

                st.markdown("#### Why It Matters:")
                st.warning("""
                **⚠️ Recession Predictor**

                Yield curve inversions have preceded almost every US recession since 1970:
                - **Average lead time**: 6-18 months before recession
                - **Accuracy**: High (but not perfect)
                - **Warning signal**: Gives policymakers and investors time to prepare
                """)

                # Show historical example
                st.markdown("#### Historical Example:")

                status = yc_analysis.current_status(spread_col='spread_10y_2y')
                recent_data = yield_data.tail(365)  # Last year

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=recent_data.index,
                    y=recent_data['spread_10y_2y'],
                    mode='lines',
                    fill='tozeroy',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.add_hline(y=0, line_dash="dash", line_color="red", line_width=2)

                fig.update_layout(
                    title="10Y-2Y Treasury Spread - Last 12 Months",
                    xaxis_title="Date",
                    yaxis_title="Spread (%)",
                    height=400,
                    annotations=[
                        dict(
                            x=recent_data.index[len(recent_data)//2],
                            y=0,
                            text="Zero Line (Inversion below this)",
                            showarrow=True,
                            arrowhead=2
                        )
                    ]
                )
                st.plotly_chart(fig, use_container_width=True)

                st.markdown("#### Current Status:")
                if status['is_inverted']:
                    st.error(f"⚠️ The yield curve is currently **INVERTED** (spread: {status['current_spread']:.2f}%)")
                else:
                    st.success(f"✓ The yield curve is currently **POSITIVE** (spread: {status['current_spread']:.2f}%)")

            else:
                st.info("💡 Try asking about: current status, inversions, lead times, accuracy, predictions, or what inversions mean")

        else:
            st.warning("🤔 I couldn't determine if this is a Phillips Curve or Yield Curve question. Please try rephrasing or use the example questions in the sidebar.")

    else:
        st.warning("Please enter a question first!")

# Information section
st.markdown("---")
st.markdown("## 📚 What Can You Ask?")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### Phillips Curve Questions

    - **Current Data**: "What is the current unemployment/inflation rate?"
    - **Trends**: "Has the Phillips Curve flattened?"
    - **Statistics**: "What's the average inflation rate?"
    - **Comparisons**: "Compare 1960s vs 2010s"
    - **Analysis**: "Show me the rolling analysis"
    - **Relationships**: "What's the correlation in the 2000s?"
    """)

with col2:
    st.markdown("""
    ### Yield Curve Questions

    - **Current Status**: "Is the yield curve inverted?"
    - **History**: "How many times has it inverted?"
    - **Predictions**: "How accurate is the yield curve?"
    - **Timing**: "What's the average lead time?"
    - **Spreads**: "What is the current 10Y-2Y spread?"
    - **Recent Events**: "When was the last inversion?"
    """)

st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>💡 Tip: Use the example questions in the sidebar to get started!</p>
</div>
""", unsafe_allow_html=True)
