"""
FRED Economic Analysis Dashboard - Home Page

Interactive dashboard for exploring economic relationships using Federal Reserve data.
"""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import config

# Page configuration
st.set_page_config(
    page_title="FRED Economic Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #555;
        text-align: center;
        padding-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .info-box {
        background-color: #e7f3ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2196F3;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📊 FRED Economic Analysis Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Exploring Key Economic Relationships Using Federal Reserve Data</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://fred.stlouisfed.org/images/fredgraph.png", width=200)
    st.markdown("---")
    st.markdown("### About This Dashboard")
    st.markdown("""
    This interactive dashboard analyzes key economic relationships using data from the
    **Federal Reserve Economic Data (FRED)** database.

    **Features:**
    - Phillips Curve Analysis
    - Yield Curve & Recession Prediction
    - Monetary Policy Transmission
    - Real-time Economic Indicators
    """)
    st.markdown("---")
    st.markdown("### Navigation")
    st.info("Use the menu above to explore different analyses.")

# Main content
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 📈 Phillips Curve")
    st.markdown("""
    Analyze the relationship between unemployment and inflation.

    **Key Questions:**
    - Has the Phillips Curve flattened?
    - How has the relationship changed over time?
    - What does this mean for policy?
    """)
    if st.button("Explore Phillips Curve →", key="pc_button", use_container_width=True):
        st.switch_page("pages/1_📈_Phillips_Curve.py")

with col2:
    st.markdown("### 📉 Yield Curve")
    st.markdown("""
    Examine yield spreads as recession predictors.

    **Key Questions:**
    - Is the yield curve inverted?
    - What's the recession probability?
    - How accurate is this indicator?
    """)
    if st.button("Explore Yield Curve →", key="yc_button", use_container_width=True):
        st.switch_page("pages/2_📉_Yield_Curve.py")

with col3:
    st.markdown("### 🏦 Monetary Policy")
    st.markdown("""
    Study how Fed policy affects the economy.

    **Key Questions:**
    - How long does policy take to work?
    - Is the Fed following the Taylor Rule?
    - What's the current policy stance?
    """)
    if st.button("Explore Monetary Policy →", key="mp_button", use_container_width=True):
        st.switch_page("pages/3_🏦_Monetary_Policy.py")

# Q&A Feature highlight
st.markdown("---")
st.markdown("## 💬 Ask Your Own Questions")

st.info("""
**New!** Have a specific question about the Phillips Curve or Yield Curve?
Ask in natural language and get instant answers with relevant charts and data!
""")

if st.button("💬 Ask Questions →", key="qa_button", type="primary", use_container_width=True):
    st.switch_page("pages/4_💬_Ask_Questions.py")

st.markdown("""
**Example questions you can ask:**
- "What is the current unemployment rate?"
- "Has the Phillips Curve flattened over time?"
- "Is the yield curve currently inverted?"
- "How accurate is the yield curve at predicting recessions?"
""")

# Information section
st.markdown("---")
st.markdown("## 📚 What You Can Learn")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### Economic Relationships

    This dashboard demonstrates three fundamental relationships in macroeconomics:

    1. **Phillips Curve**: The trade-off (or lack thereof) between unemployment and inflation
    2. **Yield Curve**: How bond market expectations signal future economic conditions
    3. **Policy Transmission**: The channels through which monetary policy affects the real economy

    Each analysis includes:
    - Interactive visualizations
    - Statistical analysis
    - Historical context
    - Current status assessment
    """)

with col2:
    st.markdown("""
    ### Data Source

    All data comes from **FRED** (Federal Reserve Economic Data), maintained by the
    Federal Reserve Bank of St. Louis.

    **Key Series Used:**
    - Unemployment Rate (UNRATE)
    - CPI & Core Inflation (CPIAUCSL, CPILFESL)
    - Treasury Rates (GS10, GS2)
    - Fed Funds Rate (DFF)
    - Recession Indicator (USREC)

    Data is automatically cached for performance and updated on demand.
    """)

# Quick stats section
st.markdown("---")
st.markdown("## 📊 Project Overview")

stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)

with stat_col1:
    st.metric(
        label="Economic Series",
        value="40+",
        help="Number of FRED data series configured"
    )

with stat_col2:
    st.metric(
        label="Analysis Modules",
        value="3",
        help="Phillips Curve, Yield Curve, Monetary Policy"
    )

with stat_col3:
    st.metric(
        label="Visualizations",
        value="15+",
        help="Interactive charts and plots"
    )

with stat_col4:
    st.metric(
        label="Time Span",
        value="60+ years",
        help="Historical data from 1960s to present"
    )

# How to use
st.markdown("---")
st.markdown("## 🚀 Getting Started")

st.markdown("""
1. **Select an analysis** from the sidebar menu or click the buttons above
2. **Explore the visualizations** - hover for details, zoom, and pan
3. **Adjust parameters** using the controls on each page
4. **Download data** or charts for your own analysis
5. **Read the interpretations** to understand economic implications

The dashboard automatically loads the latest data from FRED and applies sophisticated
statistical analyses to reveal key economic relationships.
""")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem 0;'>
    <p><strong>FRED Economic Analysis Dashboard</strong></p>
    <p>Built with Streamlit • Data from Federal Reserve Economic Data (FRED)</p>
    <p>For educational and research purposes</p>
</div>
""", unsafe_allow_html=True)
