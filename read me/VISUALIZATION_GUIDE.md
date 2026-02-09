# 📊 Dual Visualization Engine Guide

## Overview
Your Placement Sentiment Tracker now supports **TWO visualization engines**:

### 🐍 Python (Plotly) - Default
- **Interactive web-based charts**
- Real-time filtering and zooming
- Fast rendering
- No additional software required
- Perfect for exploration and analysis

### 📈 R (ggplot2) - Optional
- **Publication-quality static PNG exports**
- Professional aesthetics
- Perfect for reports and presentations
- Requires R installation
- Generates 6 pre-configured charts

---

## 🚀 Quick Start

### Using Python Visualizations (No Setup Required)
1. Run the dashboard: `python -m streamlit run app/main_dashboard.py`
2. Navigate to **"Custom Visualization"** tab
3. Create interactive charts with any data columns
4. Export as HTML or PNG

### Using R Visualizations (Requires R)

#### Step 1: Install R
**Windows:**
```powershell
# Download from https://cran.r-project.org/bin/windows/base/
# Install to default location (C:\Program Files\R\...)
# Make sure to check "Add R to PATH" during installation
```

**Verify Installation:**
```powershell
Rscript --version
```

#### Step 2: Generate R Visualizations
1. Run dashboard: `python -m streamlit run app/main_dashboard.py`
2. Select **"R Visualizations"** tab in sidebar
3. Click **"Generate R Visualizations"** button
4. Wait for processing (first run installs R packages automatically)
5. View and download PNG charts

---

## 📁 Output Locations

### Python Charts
- Downloaded individually via browser
- Available formats: HTML, PNG, SVG

### R Charts
- Saved to: `app/r_output/`
- Files generated:
  ```
  app/r_output/
  ├── ctc_by_offer_status.png
  ├── sentiment_distribution.png
  ├── top_job_domains.png
  ├── ctc_by_sentiment.png
  ├── offer_status_summary.png
  ├── ctc_distribution.png
  └── summary_stats.txt
  ```

---

## 🎯 When to Use Each Engine

### Use Python (Plotly) When:
- ✅ Exploring data interactively
- ✅ Need real-time filtering
- ✅ Want to zoom/pan charts
- ✅ Creating custom visualizations
- ✅ Sharing via web dashboard

### Use R (ggplot2) When:
- ✅ Creating reports or presentations
- ✅ Need print-quality graphics
- ✅ Want consistent professional styling
- ✅ Batch exporting multiple charts
- ✅ Academic or formal publications

---

## 🔧 Troubleshooting

### R Not Found Error
**Problem:** Dashboard shows "R is not installed or not found in PATH"

**Solutions:**
1. Install R from https://cran.r-project.org/
2. Add R to system PATH:
   - Windows: `C:\Program Files\R\R-x.x.x\bin`
   - Or use full path when running Rscript

3. Restart VS Code/Terminal after installation

### R Package Installation Issues
**Problem:** R script fails with package errors

**Solution:**
R packages install automatically on first run. If issues occur:
```R
# Run in R console or RStudio:
install.packages(c("readr", "ggplot2", "dplyr", "tidyr", "scales"))
```

### Python Package Missing
**Problem:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```powershell
# Activate virtual environment
.\.venv\Scripts\activate

# Install dependencies
pip install -r app/requirements.txt
```

---

## 📊 Visualization Comparison

| Feature | Python (Plotly) | R (ggplot2) |
|---------|----------------|-------------|
| **Interactivity** | ✅ Full | ❌ Static |
| **Quality** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Speed** | ⚡ Fast | 🐌 Slower |
| **Customization** | ✅ High | ✅ Very High |
| **Setup Required** | ❌ No | ✅ Yes (R) |
| **Export Formats** | HTML, PNG, SVG | PNG |
| **Best For** | Exploration | Publication |

---

## 💡 Pro Tips

1. **Use Both!** Python for exploration, R for final reports
2. **Batch Export:** R generates all 6 charts at once
3. **Custom Python Charts:** Create unlimited custom visualizations
4. **Download Options:** All charts downloadable in multiple formats
5. **Version Control:** R charts are reproducible and consistent

---

## 📝 Chart Catalog

### Python - Unlimited Options
Create any combination from:
- Scatter, Line, Bar, Pie, Donut
- Box, Violin, Histogram
- Heatmap, Sunburst, Treemap
- And more!

### R - 6 Pre-configured Charts
1. **CTC by Offer Status** - Box plot with overlaid points
2. **Sentiment Distribution** - Pie chart with percentages
3. **Top Job Domains** - Horizontal bar chart
4. **CTC by Sentiment** - Violin plot with quartiles
5. **Offer Status Summary** - Vertical bar chart
6. **CTC Distribution** - Histogram with density curve

---

## 🎓 Example Workflows

### For Academic Report:
1. Use Python to explore patterns
2. Generate R visualizations for report
3. Download all R PNGs as ZIP
4. Include in LaTeX/Word document

### For Presentation:
1. Create custom Python charts
2. Export interactive HTML for demo
3. Generate R PNGs for slides
4. Use both in presentation

### For Analysis:
1. Use Python interactive charts
2. Filter and zoom to find insights
3. Export specific charts as needed
4. Document findings

---

## 📞 Need Help?

- Check the dashboard's built-in help sections
- Review error messages in terminal
- Ensure data file exists: `data/placement_cleaned_for_R.csv`
- Verify virtual environment is activated

**Happy Visualizing! 🎨📊**
