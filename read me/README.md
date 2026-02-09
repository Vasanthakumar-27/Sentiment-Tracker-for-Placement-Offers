!!
command for run::
python -m streamlit run app/main_dashboard.py
!!
A clean, professional dashboard for analyzing student placement data with sentiment analysis and interactive visualizations.


# 🎯 Placement Sentiment Tracker

## 📁 Project Structure

```
📦 Placement Sentiment Tracker
├── 🚀 run.py                          # Main launcher script
├── 📱 app/
│   └── main_dashboard.py              # Streamlit dashboard application
├── 🛠️ src/
│   └── data_processing.py             # Data cleaning utilities
├── 🔧 utils/
│   └── clean_data.py                  # Data preprocessing script
├── 📊 data/
│   ├── placement_raw_1000_uncleaned.xlsx     # Raw input data
│   └── placement_cleaned_for_R.csv           # Cleaned output data
├── 🐍 .venv/                          # Virtual environment
└── 📖 README.md                       # This file
```

## 🚀 Quick Start

### Method 1: Simple Launch (Recommended)
1. **Double-click** `launch_dashboard.bat` (Windows)
2. **Or run** `launch_dashboard.ps1` in PowerShell
3. **Or execute** `python launch.py` in terminal

### Method 2: Direct Launch
```powershell
# Activate virtual environment
.venv\Scripts\activate

# Launch enhanced dashboard
streamlit run main_dashboard.py
```

### Method 3: Original Dashboard
```powershell
# Launch original dashboard
python -m streamlit run dashboard/app.py
```

## 📋 Navigation Guide

### 📈 **Overview Page**
- **Dashboard Metrics**: Key performance indicators
- **Data Preview**: Sample of the dataset
- **Quick Insights**: Automated analysis summary

### 🎭 **Sentiment Analysis**
- **Sentiment Distribution**: Pie chart of positive/negative/neutral sentiments
- **Emotion Mapping**: Bar chart of specific emotions
- **Sentiment Trends**: Analysis over different dimensions

### 📊 **Placement Analytics**  
- **CTC Analysis**: Salary distribution by job domain
- **Offer Status Tracking**: Success rates by location and domain
- **Domain Performance**: Comparative analysis across fields

### 🔬 **Advanced Analytics**
- **Correlation Analysis**: CTC vs sentiment relationships
- **Success Predictions**: Domain-wise placement probability
- **Statistical Insights**: Advanced data exploration

### 🎨 **Custom Visualization**
- **Interactive Builder**: Create custom charts
- **Multiple Plot Types**: Choose from 5+ visualization options
- **Dynamic Filtering**: Color and size encoding options

## Troubleshooting
- If the dashboard fails to load, check that `data/placement_cleaned_export.csv` exists and is not empty.
- For large datasets, limit filters or use efficient pandas operations.
- If chart export fails, ensure Plotly is up to date.

## R-based Visualizations (optional)

The dashboard can optionally run `dashboard/visualize.R` to produce PNG images for the compulsory visuals. By default the app uses Python/Plotly visuals (fast and self-contained). Use R visuals only if you have R installed on your machine and `Rscript.exe` is available on `PATH`.

Windows install steps (recommended):

- Option A — Fast, system installer (recommended):
   1. Download the Windows installer from CRAN: https://cran.r-project.org/bin/windows/base/
   2. Run the installer and accept defaults. Ensure the installer adds R to the system `PATH` (there's an option during install).

- Option B — winget (may require Windows 10/11 and winget availability):
   ```powershell
   winget install --exact --id RProject.R
   ```
   If `winget` fails or you lack permissions, fall back to the manual installer (Option A).

After installation:

- Open a new PowerShell window and run `Rscript --version` — it should print the Rscript version.
- In the dashboard, open the **Visualizations** tab and enable the checkbox `Enable R-based visualizations (optional)`. The app will then attempt to run `visualize.R` and display produced PNGs.

Notes:
- Installing R may require administrator privileges depending on your machine policies.
- The app will attempt to install required R packages (`readr`, `ggplot2`, `dplyr`, `tidyr`) automatically when running R; this requires internet access.
- If you prefer not to install R, the Python/Plotly visuals are a full-featured fallback and are shown by default.

## Example Screenshots
- ![Dashboard Main](screenshots/dashboard_main.png)
- ![Filters and Chart](screenshots/dashboard_filters_chart.png)

## Requirements
- Python 3.10+
- Streamlit, pandas, plotly, openpyxl

## Contributing
Pull requests and suggestions welcome!

---
For more help, contact the project maintainer.
