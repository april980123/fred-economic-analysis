# FRED Economic Analysis Dashboard

Interactive web dashboard for exploring key economic relationships using Federal Reserve data.

## Features

### 🏠 Home Page
- Overview of all analyses
- Quick navigation
- Project statistics

### 📈 Phillips Curve Analysis
- Interactive scatter plots by time period
- Rolling window regression analysis
- Statistical flattening tests
- Time series visualizations
- Customizable parameters

### 📉 Yield Curve & Recession Prediction
- Historical yield spreads with recession periods
- Inversion detection and analysis
- Recession prediction performance metrics
- Lead time analysis
- Current status and risk assessment

### 🏦 Monetary Policy Transmission
- Policy response analysis
- Taylor Rule comparison
- Policy regime identification
- Lag analysis
- Effectiveness assessment

## Installation

### 1. Install Dependencies

```bash
# Make sure you're in the project root directory
cd /Users/aprilguo/Desktop/claude_code/interview_project

# Install required packages
pip install -r requirements.txt
```

The dashboard requires:
- `streamlit` - Web framework
- All existing project dependencies

### 2. Verify Setup

Make sure you have:
- ✓ Created `.env` file with FRED_API_KEY
- ✓ Installed all dependencies
- ✓ Tested the basic data loading (run `python test_setup.py`)

## Running the Dashboard

### Start the Dashboard

From the project root directory:

```bash
streamlit run dashboard/Home.py
```

The dashboard will automatically open in your default web browser at `http://localhost:8501`

### Command Line Options

```bash
# Run on a specific port
streamlit run dashboard/Home.py --server.port 8502

# Run without auto-opening browser
streamlit run dashboard/Home.py --server.headless true

# Enable development mode (auto-reload on file changes)
streamlit run dashboard/Home.py --server.runOnSave true
```

## Using the Dashboard

### Navigation

1. **Home Page**: Start here for an overview
2. **Sidebar Menu**: Select different analyses
3. **Page Controls**: Adjust parameters for each analysis
4. **Interactive Charts**: Hover, zoom, pan, and download

### Customization

Each analysis page includes sidebar controls:

#### Phillips Curve
- Date range selection
- Inflation measure (Core CPI, CPI, PCE)
- Rolling window size
- Period comparison

#### Yield Curve
- Date range selection
- Spread measure (10Y-2Y, 10Y-3M)
- Automatic recession shading
- Real-time status

#### Monetary Policy
- Target variable selection
- Lag analysis
- Taylor Rule parameters
- Policy regime classification

### Data Updates

The dashboard automatically:
- ✓ Loads latest data from FRED
- ✓ Caches data for performance
- ✓ Updates visualizations in real-time
- ✓ Recalculates statistics on parameter changes

### Performance

- **First load**: 10-30 seconds (fetches data from FRED)
- **Subsequent loads**: <1 second (uses cache)
- **Parameter changes**: 1-3 seconds (recalculates)

The dashboard uses Streamlit's caching to minimize API calls and improve performance.

## Features

### Interactive Visualizations

All charts are built with Plotly and support:
- Hover tooltips with detailed information
- Zoom and pan
- Download as PNG
- Dynamic updates based on parameters

### Statistical Analysis

- OLS regression with diagnostics
- Rolling window analysis
- Hypothesis testing
- Correlation analysis
- Predictive modeling

### Export Options

- Download charts as PNG images
- View underlying data tables
- Copy summary statistics
- Generate text reports

## Troubleshooting

### Dashboard Won't Start

**Error**: `ModuleNotFoundError: No module named 'streamlit'`

**Solution**:
```bash
pip install -r requirements.txt
```

### Data Loading Errors

**Error**: `FRED_API_KEY not found`

**Solution**:
1. Make sure `.env` file exists in project root
2. Verify it contains: `FRED_API_KEY=your_key_here`
3. Restart the dashboard

### Slow Performance

**Issue**: Dashboard is slow to load

**Solutions**:
1. First load is always slower (fetching from FRED)
2. Subsequent loads use cache
3. Clear cache with: `streamlit cache clear`
4. Reduce date range for faster analysis

### Port Already in Use

**Error**: `Port 8501 is already in use`

**Solution**:
```bash
# Use a different port
streamlit run dashboard/Home.py --server.port 8502
```

## Development

### File Structure

```
dashboard/
├── Home.py                          # Main entry point
├── pages/
│   ├── 1_📈_Phillips_Curve.py       # Phillips Curve analysis
│   ├── 2_📉_Yield_Curve.py          # Yield curve analysis
│   └── 3_🏦_Monetary_Policy.py      # Monetary policy analysis
└── README.md                        # This file
```

### Adding New Pages

1. Create new file in `dashboard/pages/` with format: `N_🔬_Page_Name.py`
2. Use existing pages as templates
3. Import required modules from `src/`
4. Use `@st.cache_data` for data loading
5. Follow Streamlit page structure

### Customizing Styling

Edit CSS in each page's `st.markdown()` blocks:

```python
st.markdown("""
<style>
    .your-custom-class {
        /* Your CSS here */
    }
</style>
""", unsafe_allow_html=True)
```

## Tips

### Best Practices

1. **Start Narrow**: Begin with shorter date ranges, expand as needed
2. **Use Cache**: Let the cache warm up on first load
3. **Save Favorites**: Bookmark dashboard URL with parameters
4. **Export Important Findings**: Download charts for reports
5. **Compare Periods**: Use side-by-side browser windows

### Keyboard Shortcuts

- `Ctrl/Cmd + R`: Reload dashboard
- `C`: Clear cache (in-app)
- `R`: Re-run analysis (in-app)

### Mobile Access

The dashboard works on mobile devices:
- Responsive layout
- Touch-friendly controls
- Simplified navigation on small screens

## Resources

- **Streamlit Docs**: https://docs.streamlit.io
- **Plotly Docs**: https://plotly.com/python/
- **FRED Website**: https://fred.stlouisfed.org

## Support

For issues or questions:
1. Check this README
2. Review error messages carefully
3. Verify .env configuration
4. Check FRED API status

## Next Steps

After exploring the dashboard:
1. Try different parameter combinations
2. Export charts for presentations
3. Compare results across time periods
4. Extend with custom analyses
5. Share insights with others

Enjoy exploring economic data!
