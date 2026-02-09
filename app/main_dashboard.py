"""
Enhanced Placement Sentiment Tracker Dashboard
A comprehensive GUI application with multiple visualization options and interactive features.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import numpy as np
import tempfile
import os
import subprocess
import shutil
import io
import base64
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="Placement Sentiment Tracker",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Watson Emotion Analysis Configuration
WATSON_EMOTIONS = {
    'happy': {'emoji': '😊', 'color': '#FFD700', 'description': 'Happy and satisfied'},
    'disappointed': {'emoji': '😢', 'color': '#4682B4', 'description': 'Disappointed or let down'},
    'nervous': {'emoji': '😰', 'color': '#9370DB', 'description': 'Anxious or nervous'},
    'excited': {'emoji': '🎉', 'color': '#FF69B4', 'description': 'Excited and enthusiastic'},
    'confident': {'emoji': '💪', 'color': '#4169E1', 'description': 'Confident and assured'},
    'unknown': {'emoji': '❓', 'color': '#808080', 'description': 'Unknown or unclassified'},
    # Additional Watson emotions
    'joy': {'emoji': '😄', 'color': '#FFB84D', 'description': 'Joyful and delighted'},
    'sadness': {'emoji': '😔', 'color': '#5A9FD4', 'description': 'Sad or sorrowful'},
    'anger': {'emoji': '😠', 'color': '#DC143C', 'description': 'Frustrated or angry'},
    'fear': {'emoji': '😨', 'color': '#8B668B', 'description': 'Fearful or worried'},
    'surprise': {'emoji': '😲', 'color': '#FF6347', 'description': 'Surprised or shocked'}
}

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    .insight-box {
        background-color: #f0f2f6;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .stSelectbox label {
        color: #1f77b4;
        font-weight: bold;
    }
    .emotion-card {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .emotion-bar {
        height: 8px;
        border-radius: 4px;
        margin-top: 0.5rem;
        transition: width 0.3s ease;
    }
    .watson-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 1.5rem;
        color: white;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title with emoji
st.markdown('<h1 class="main-header">Placement Sentiment Tracker Dashboard</h1>', unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the placement data with comprehensive error handling"""
    try:
        # Try multiple possible paths
        possible_paths = [
            Path("data/placement_cleaned_for_R.csv"),  # When run from project root
            Path("app/data/placement_cleaned_for_R.csv"),  # When run from app folder or app data
            Path("../data/placement_cleaned_for_R.csv"),  # When run from app folder
            Path(__file__).parent.parent / "data" / "placement_cleaned_for_R.csv",  # Absolute path
            Path("V:/Documents/DEV/dev code/data/placement_cleaned_for_R.csv")  # Full absolute path
        ]
        
        for data_path in possible_paths:
            if data_path.exists():
                try:
                    df = pd.read_csv(data_path)
                    # Validate required columns exist
                    required_cols = ['Student_ID', 'CTC_LPA', 'Offer_Status', 'Sentiment_Label']
                    missing_cols = [col for col in required_cols if col not in df.columns]
                    
                    if missing_cols:
                        st.warning(f"Data loaded but missing columns: {missing_cols}. Some features may not work.")
                    
                    st.success(f"✅ Data loaded successfully: {len(df)} records from {data_path.name}")
                    return df
                    
                except Exception as e:
                    st.warning(f"Could not read {data_path}: {str(e)}")
                    continue
        
        # If no data found, show helpful error
        st.error("📁 Data file not found. Please ensure 'placement_cleaned_for_R.csv' exists in the data folder.")
        with st.expander("🔍 Troubleshooting Data Issues", expanded=True):
            st.markdown("""
            **Possible Solutions:**
            1. Check if the data file exists in the `data/` folder
            2. Run the data cleaning script first: `python utils/clean_data.py`
            3. Verify the file name is exactly: `placement_cleaned_for_R.csv`
            4. Check file permissions and ensure it's not open in another program
            
            **Expected File Location:**
            ```
            project_folder/
            ├── data/
            │   └── placement_cleaned_for_R.csv  ← Should be here
            ├── app/
            │   └── main_dashboard.py
            ```
            """)
        return None
        
    except Exception as e:
        st.error(f"❌ Unexpected error loading data: {str(e)}")
        return None

@st.cache_data
def get_data_summary(df):
    """Generate data summary statistics"""
    if df is None:
        return {}
    
    return {
        'total_students': len(df),
        'avg_ctc': df['CTC_LPA'].mean(),
        'max_ctc': df['CTC_LPA'].max(),
        'min_ctc': df['CTC_LPA'].min(),
        'offered_count': len(df[df['Offer_Status'] == 'Offered']),
        'pending_count': len(df[df['Offer_Status'] == 'Pending']),
        'not_offered_count': len(df[df['Offer_Status'] == 'Not Offered']),
        'positive_sentiment': len(df[df['Sentiment_Label'] == 'Positive']),
        'negative_sentiment': len(df[df['Sentiment_Label'] == 'Negative']),
        'neutral_sentiment': len(df[df['Sentiment_Label'] == 'Neutral'])
    }

def analyze_watson_emotions(df):
    """
    Analyze emotions in the dataset using Watson-style emotion mapping
    Returns emotion distribution and scores
    """
    emotion_data = {}
    
    if 'Emotion_Tag' not in df.columns:
        return None
    
    # Map emotion tags to Watson emotions
    for emotion, config in WATSON_EMOTIONS.items():
        # Count occurrences (case-insensitive match)
        count = df['Emotion_Tag'].str.lower().str.contains(emotion, na=False).sum()
        if count > 0:
            emotion_data[emotion] = {
                'count': count,
                'percentage': (count / len(df)) * 100,
                'emoji': config['emoji'],
                'color': config['color'],
                'description': config['description']
            }
    
    return emotion_data

def display_watson_emotion_card(emotion_name, emotion_info, total_records):
    """Display a single emotion card with emoji, bar, and stats"""
    percentage = emotion_info['percentage']
    count = emotion_info['count']
    emoji = emotion_info['emoji']
    color = emotion_info['color']
    description = emotion_info['description']
    
    st.markdown(f"""
    <div class="emotion-card" style="border-left-color: {color};">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 2rem;">{emoji}</span>
                <div>
                    <div style="font-weight: bold; font-size: 1.1rem; color: #333;">
                        {emotion_name.title()}
                    </div>
                    <div style="color: #666; font-size: 0.85rem;">
                        {description}
                    </div>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.5rem; font-weight: bold; color: {color};">
                    {percentage:.1f}%
                </div>
                <div style="color: #666; font-size: 0.85rem;">
                    {count} students
                </div>
            </div>
        </div>
        <div style="margin-top: 10px;">
            <div class="emotion-bar" style="width: {percentage}%; background-color: {color};"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def display_watson_analysis_section(df):
    """Display comprehensive Watson emotion analysis section"""
    st.markdown("""
    <div class="watson-container">
        <h2 style="margin: 0; color: white;">🧠 Watson Emotion Analysis</h2>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">
            AI-powered emotion detection and sentiment insights from student placement data
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Analyze emotions
    emotion_data = analyze_watson_emotions(df)
    
    if not emotion_data:
        st.info("💡 Emotion analysis is not available for this dataset. Add an 'Emotion_Tag' column to enable Watson emotion insights.")
        return
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_emotions = len(emotion_data)
    top_emotion = max(emotion_data.items(), key=lambda x: x[1]['percentage'])
    total_analyzed = sum(e['count'] for e in emotion_data.values())
    avg_intensity = np.mean([e['percentage'] for e in emotion_data.values()])
    
    with col1:
        st.metric("Emotions Detected", f"{total_emotions}", 
                 delta=f"{top_emotion[0].title()}", delta_color="off")
    
    with col2:
        st.metric("Top Emotion", f"{top_emotion[1]['emoji']} {top_emotion[0].title()}", 
                 delta=f"{top_emotion[1]['percentage']:.1f}%")
    
    with col3:
        st.metric("Students Analyzed", f"{total_analyzed}", 
                 delta=f"of {len(df)} total")
    
    with col4:
        st.metric("Avg Intensity", f"{avg_intensity:.1f}%", 
                 delta="Emotion strength")
    
    st.markdown("---")
    
    # Display emotion cards
    st.subheader("📊 Emotion Distribution")
    
    # Sort by percentage
    sorted_emotions = sorted(emotion_data.items(), key=lambda x: x[1]['percentage'], reverse=True)
    
    # Display in two columns
    col_left, col_right = st.columns(2)
    
    for idx, (emotion_name, emotion_info) in enumerate(sorted_emotions):
        if idx % 2 == 0:
            with col_left:
                display_watson_emotion_card(emotion_name, emotion_info, len(df))
        else:
            with col_right:
                display_watson_emotion_card(emotion_name, emotion_info, len(df))
    
    # Emotion correlation with CTC
    if 'CTC_LPA' in df.columns:
        st.markdown("---")
        st.subheader("💰 Emotion vs CTC Analysis")
        
        # Create emotion-CTC chart
        emotion_ctc_data = []
        for emotion in emotion_data.keys():
            mask = df['Emotion_Tag'].str.lower().str.contains(emotion, na=False)
            if mask.sum() > 0:
                avg_ctc = df[mask]['CTC_LPA'].mean()
                emotion_ctc_data.append({
                    'Emotion': f"{WATSON_EMOTIONS[emotion]['emoji']} {emotion.title()}",
                    'Average CTC': avg_ctc,
                    'Color': WATSON_EMOTIONS[emotion]['color']
                })
        
        if emotion_ctc_data:
            emotion_ctc_df = pd.DataFrame(emotion_ctc_data).sort_values('Average CTC', ascending=True)
            
            fig = go.Figure(data=[
                go.Bar(
                    x=emotion_ctc_df['Average CTC'],
                    y=emotion_ctc_df['Emotion'],
                    orientation='h',
                    marker=dict(
                        color=emotion_ctc_df['Color'],
                        line=dict(color='white', width=2)
                    ),
                    text=emotion_ctc_df['Average CTC'].round(2),
                    textposition='outside',
                )
            ])
            
            fig.update_layout(
                title="Average CTC by Emotion Type",
                xaxis_title="Average CTC (LPA)",
                yaxis_title="Emotion",
                height=400,
                template="plotly_white",
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)

def create_interactive_plots(df, plot_type, x_col, y_col, color_col=None, size_col=None):
    """Create interactive plotly visualizations"""
    if df is None:
        return None
    
    if plot_type == "Scatter Plot":
        fig = px.scatter(
            df, x=x_col, y=y_col, 
            color=color_col, 
            size=size_col if size_col else None,
            hover_data=['Student_Name', 'Job_Domain', 'Job_Location'],
            title=f"{plot_type}: {x_col} vs {y_col}",
            template="plotly_white"
        )
    elif plot_type == "Bar Chart":
        if x_col in df.columns:
            fig = px.bar(
                df.groupby(x_col).size().reset_index(name='Count'),
                x=x_col, y='Count',
                color=x_col if color_col is None else color_col,
                title=f"Distribution of {x_col}",
                template="plotly_white"
            )

    elif plot_type == "Box Plot":
        fig = px.box(
            df, x=x_col, y=y_col,
            color=color_col,
            title=f"Box Plot: {y_col} by {x_col}",
            template="plotly_white"
        )
    elif plot_type == "Violin Plot":
        fig = px.violin(
            df, x=x_col, y=y_col,
            color=color_col,
            title=f"Violin Plot: {y_col} by {x_col}",
            template="plotly_white"
        )

    elif plot_type == "Pie Chart":
        value_counts = df[x_col].value_counts()
        fig = px.pie(
            values=value_counts.values,
            names=value_counts.index,
            title=f"Pie Chart: Distribution of {x_col}",
            template="plotly_white"
        )

    else:  # Default to scatter
        fig = px.scatter(
            df, x=x_col, y=y_col,
            color=color_col,
            title=f"Scatter Plot: {x_col} vs {y_col}",
            template="plotly_white"
        )
    
    fig.update_layout(
        height=600,
        showlegend=True,
        font=dict(size=12),
        title_font_size=16
    )
    
    return fig

def create_dashboard_metrics(summary):
    """Create dashboard metrics display"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            f"""
            <div class="metric-container">
                <h3>👥 Total Students</h3>
                <h2>{summary['total_students']}</h2>
            </div>
            """, 
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            f"""
            <div class="metric-container">
                <h3>Average CTC (LPA)</h3>
                <h2>{summary['avg_ctc']:.2f}</h2>
            </div>
            """, 
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            f"""
            <div class="metric-container">
                <h3>Students Offered</h3>
                <h2>{summary['offered_count']}</h2>
            </div>
            """, 
            unsafe_allow_html=True
        )
    
    with col4:
        st.markdown(
            f"""
            <div class="metric-container">
                <h3>Positive Sentiment</h3>
                <h2>{summary['positive_sentiment']}</h2>
            </div>
            """, 
            unsafe_allow_html=True
        )





def main():
    """Main application function"""
    # Main title

    st.markdown("*Dashboard for placement data analysis and visualization*")
    
    # Load data with user guidance
    df = load_data()
    
    if df is None:
        st.markdown("### 🚀 Welcome to Placement Sentiment Tracker!")
        st.markdown("To get started, please ensure your data is properly set up.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            #### 📊 What This Dashboard Does:
            - **Analyze placement data** with interactive charts
            - **Track sentiment** across different job domains
            - **Monitor CTC trends** and offer statuses
            - **Generate insights** for placement strategy
            """)
        
        with col2:
            st.markdown("""
            #### 🛠️ Quick Setup Steps:
            1. **Prepare your data** (Excel/CSV format)
            2. **Run data cleaning**: `python utils/clean_data.py`
            3. **Refresh this page** to load your data
            4. **Start exploring** your placement insights!
            """)
        
        st.info("💡 **Tip**: Make sure your data includes columns like Student_ID, CTC_LPA, Job_Domain, Offer_Status, and Sentiment_Label for best results.")
        return
    
    # Get data summary
    summary = get_data_summary(df)
    
    # Sidebar for navigation only
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a section:",
        ["Overview", "Custom Visualization"]
    )
    
    # Add help section in sidebar
    with st.sidebar:
        st.markdown("---")
        with st.expander("📚 Help & Tips", expanded=False):
            st.markdown("""
            **🎯 Quick Start:**
            1. **Overview**: See data summary & metrics
            2. **Custom Viz**: Create interactive charts
            
            **📊 Chart Types:**
            - **Bar/Pie**: Category distributions
            - **Scatter**: Numeric relationships  
            - **Box/Violin**: Statistical analysis
            - **Heatmap**: Category correlations
            
            **💡 Pro Tips:**
            - Use filters to focus on specific data
            - Color coding reveals patterns
            - Export charts for presentations
            - Check data column info before creating charts
            """)
            
        st.markdown("---")
        st.markdown("**📊 Data Status:**")
        if df is not None:
            st.success(f"✅ {len(df)} records loaded")
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            st.info(f"📈 {len(numeric_cols)} numeric columns")
            st.info(f"📝 {len(categorical_cols)} text columns")
        else:
            st.error("❌ No data loaded")

    # Main content based on selection
    if page == "Overview":
        st.markdown("## 📊 Dashboard Overview")
        create_dashboard_metrics(summary)
        
        # Watson Emotion Analysis Section
        st.markdown("---")
        display_watson_analysis_section(df)
        
        # Data Management Section
        st.markdown("---")
        st.markdown("## 💾 Data Management")
        
        data_col1, data_col2, data_col3 = st.columns(3)
        
        with data_col1:
            # Download Dataset
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"placement_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                help="Download current dataset",
                use_container_width=True
            )
            
        with data_col2:
            # Refresh data
            if st.button("🔄 Refresh Data", help="Reload data from source", use_container_width=True):
                st.cache_data.clear()
                st.rerun()
                
        with data_col3:
            # Data info
            if st.button("ℹ️ Data Info", help="Show detailed data information", use_container_width=True):
                st.success("📊 Data information displayed below!")
                
        # Show data info when button is clicked
        if st.session_state.get('show_data_info', False):
            with st.expander("📋 Detailed Data Information", expanded=True):
                st.dataframe(df.describe(include='all'))
                st.markdown("**Data Types:**")
                st.dataframe(df.dtypes.to_frame('Data Type'))
        
        # Full Dataset Display
        st.subheader("Complete Dataset")
        st.info(f"📊 Showing all {len(df)} rows with {len(df.columns)} columns")
        
        # Add search and filter options
        col_search1, col_search2 = st.columns(2)
        with col_search1:
            search_column = st.selectbox("Search in column:", ["All Columns"] + df.columns.tolist())
        with col_search2:
            search_term = st.text_input("Search term:", placeholder="Enter search term...")
        
        # Apply search filter
        display_df = df.copy()
        if search_term:
            if search_column == "All Columns":
                # Search across all text columns
                text_cols = df.select_dtypes(include=['object']).columns
                mask = df[text_cols].astype(str).apply(
                    lambda x: x.str.contains(search_term, case=False, na=False)
                ).any(axis=1)
                display_df = df[mask]
            else:
                # Search in specific column
                if df[search_column].dtype == 'object':
                    mask = df[search_column].astype(str).str.contains(search_term, case=False, na=False)
                    display_df = df[mask]
                else:
                    try:
                        # For numeric columns, try exact match
                        numeric_search = float(search_term)
                        mask = df[search_column] == numeric_search
                        display_df = df[mask]
                    except ValueError:
                        st.warning("For numeric columns, please enter a valid number")
                        display_df = df.copy()
        
        if len(display_df) != len(df):
            st.success(f"🔍 Found {len(display_df)} matching records out of {len(df)} total")
        
        # Display full dataset with pagination-like interface
        st.dataframe(display_df, width='stretch', height=600, use_container_width=True)
    
    elif page == "Custom Visualization":
        st.subheader("🎨 Visualization Builder")
        
        # Quick Templates Section
        st.markdown("### 🚀 Quick Templates")
        st.markdown("*Click to instantly create pre-configured charts*")
        
        template_col1, template_col2, template_col3 = st.columns(3)
        
        # Initialize session state for template selection
        if 'selected_template' not in st.session_state:
            st.session_state['selected_template'] = None
        
        with template_col1:
            if st.button("📊 Sentiment vs Domain", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Bar Chart',
                    'x': 'Job_Domain',
                    'y': None,
                    'color': 'Sentiment_Label'
                }
            if st.button("🍩 Offer Status", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Donut Chart',
                    'x': 'Offer_Status',
                    'y': None,
                    'color': None
                }
        
        with template_col2:
            if st.button("🥧 Emotion Distribution", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Pie Chart',
                    'x': 'Emotion_Tag',
                    'y': None,
                    'color': None
                }
            if st.button("🔥 Emotion Heatmap", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Heatmap',
                    'x': 'Job_Domain',
                    'y': 'Emotion_Tag',
                    'color': None
                }
        
        with template_col3:
            if st.button("📈 CTC vs Sentiment", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Histogram',
                    'x': 'CTC_LPA',
                    'y': None,
                    'color': 'Sentiment_Label'
                }
            if st.button("📉 Sentiment Trend", use_container_width=True, type="secondary"):
                st.session_state['selected_template'] = {
                    'type': 'Line Chart',
                    'x': 'Job_Domain',
                    'y': 'CTC_LPA',
                    'color': 'Sentiment_Label'
                }
        
        st.markdown("---")
        
        # Enhanced chart type selection with more options
        col1, col2 = st.columns(2)
        
        # Apply template if selected
        if st.session_state['selected_template']:
            template = st.session_state['selected_template']
            default_plot_type = template['type']
            st.info(f"📌 Template applied: {template['type']} - Scroll down to customize and generate")
        else:
            default_plot_type = "Bar Chart"
        
        with col1:
            plot_type = st.selectbox(
                "Select Chart Type:",
                ["Bar Chart", "Pie Chart", "Donut Chart", "Box Plot", "Scatter Plot", 
                 "Line Chart", "Heatmap", "Violin Plot", "Histogram", "Sunburst Chart"],
                index=["Bar Chart", "Pie Chart", "Donut Chart", "Box Plot", "Scatter Plot", 
                       "Line Chart", "Heatmap", "Violin Plot", "Histogram", "Sunburst Chart"].index(default_plot_type),
                help="Choose from various professional chart types"
            )
            
        with col2:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%);
                color: white;
                padding: 1rem;
                border-radius: 10px;
                margin: 0.5rem 0;
            ">
                <h4 style="margin: 0 0 0.5rem 0;">{plot_type}</h4>
                <p style="margin: 0; font-size: 13px;">{get_plot_description(plot_type)}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Enhanced dynamic parameter selection with column filtering
        st.markdown("Filter")
        
        # Smart column categorization
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        
        # Column-specific filtering section
        with st.expander("Filter data by column values", expanded=False):
            filter_col1, filter_col2, filter_col3 = st.columns(3)
            
            with filter_col1:
                filter_column = st.selectbox(
                    "Filter by column:", 
                    ["None"] + df.columns.tolist(),
                    help="Choose a column to filter data"
                )
                
            with filter_col2:
                if filter_column != "None":
                    unique_values = df[filter_column].unique().tolist()
                    if df[filter_column].dtype in ['object']:
                        selected_values = st.multiselect(
                            f"Select {filter_column} values:",
                            unique_values,
                            default=unique_values[:5] if len(unique_values) > 5 else unique_values
                        )
                    else:
                        min_val = float(df[filter_column].min())
                        max_val = float(df[filter_column].max())
                        selected_range = st.slider(
                            f"Select {filter_column} range:",
                            min_val, max_val, (min_val, max_val)
                        )
                else:
                    selected_values = None
                    selected_range = None
            
            with filter_col3:
                if filter_column != "None":
                    # Apply filtering
                    if df[filter_column].dtype in ['object'] and selected_values:
                        df_filtered = df[df[filter_column].isin(selected_values)]
                        st.info(f"Filtered to {len(df_filtered)} rows")
                    elif df[filter_column].dtype in ['int64', 'float64'] and selected_range:
                        df_filtered = df[(df[filter_column] >= selected_range[0]) & 
                                       (df[filter_column] <= selected_range[1])]
                        st.info(f"Filtered to {len(df_filtered)} rows")
                    else:
                        df_filtered = df
                else:
                    df_filtered = df
                    st.info(f"No filter applied ({len(df)} rows)")
        
        # Use filtered dataframe for visualization
        if 'df_filtered' not in locals():
            df_filtered = df
            
        col3, col4, col5 = st.columns(3)
        
        # Get template defaults if available
        template = st.session_state.get('selected_template', {})
        default_x = template.get('x') if template else None
        default_y = template.get('y') if template else None
        default_color = template.get('color') if template else None
        
        with col3:
            # Dynamic help text for X-axis based on chart type
            x_help_texts = {
                "Bar Chart": "📊 Any column (categorical recommended for clear bars)",
                "Pie Chart": "🥧 Categorical column (will show distribution of categories)",
                "Donut Chart": "🍩 Categorical column (will show distribution of categories)",
                "Scatter Plot": "📈 Numeric column required (plotted against Y-axis)",
                "Box Plot": "📦 Categorical column (groups for comparison)",
                "Line Chart": "📉 Any column (often time/order based)",
                "Heatmap": "🔥 Categorical column (rows of heatmap)",
                "Violin Plot": "🎻 Categorical column (groups for comparison)",
                "Histogram": "📊 Numeric column recommended (shows distribution)",
                "Sunburst Chart": "☀️ Categorical column (hierarchical segments)"
            }
            
            if plot_type in ["Heatmap", "Sunburst Chart"]:
                st.info("Auto-configured axes for this chart type")
                x_col = default_x if default_x else (categorical_cols[0] if categorical_cols else df.columns.tolist()[0])
            elif plot_type in ["Histogram", "Violin Plot"]:
                available_cols = numeric_cols + categorical_cols
                default_idx = available_cols.index(default_x) if default_x and default_x in available_cols else 0
                x_col = st.selectbox("Data Column:", available_cols,
                                   index=default_idx,
                                   help=x_help_texts.get(plot_type, "Select the main data column to analyze"))
            else:
                available_cols = numeric_cols if plot_type == "Scatter Plot" else df.columns.tolist()
                default_idx = available_cols.index(default_x) if default_x and default_x in available_cols else 0
                x_col = st.selectbox("X-axis:", available_cols,
                                   index=default_idx,
                                   help=x_help_texts.get(plot_type, "Primary axis for your visualization"))
            
        with col4:
            # Dynamic help text for Y-axis based on chart type
            y_help_texts = {
                "Scatter Plot": "📈 Numeric column required (values to plot against X)",
                "Box Plot": "📦 Numeric column required (values to analyze by groups)",
                "Line Chart": "📉 Numeric column required (values to connect with lines)",
                "Violin Plot": "🎻 Numeric column required (distribution to analyze)",
                "Heatmap": "🔥 Categorical column (columns of heatmap matrix)"
            }
            
            if plot_type in ["Scatter Plot", "Box Plot", "Line Chart", "Violin Plot"]:
                default_idx = numeric_cols.index(default_y) if default_y and default_y in numeric_cols else 0
                y_col = st.selectbox("Y-axis (Numeric Required):", numeric_cols,
                                   index=default_idx,
                                   help=y_help_texts.get(plot_type, "Numeric values for analysis"))
            elif plot_type in ["Pie Chart", "Donut Chart", "Sunburst Chart"]:
                st.info("📊 Y-axis: Auto-calculated as counts/percentages")
                y_col = None
            elif plot_type == "Heatmap":
                default_idx = categorical_cols.index(default_y) if default_y and default_y in categorical_cols else 0
                y_col = st.selectbox("Y-axis (Categorical Required):", categorical_cols,
                                   index=default_idx,
                                   help=y_help_texts.get(plot_type, "Secondary categorical variable"))
            elif plot_type == "Histogram":
                st.info("📊 Y-axis: Auto-calculated as frequency counts")
                y_col = None
            else:  # Bar Chart
                st.info("📊 Y-axis: Auto-calculated as counts per category")
                y_col = None
                
        with col5:
            # Dynamic help text for Color based on chart type
            color_help_texts = {
                "Bar Chart": "🎨 Categorical column (different colors per category)",
                "Pie Chart": "🎨 Not applicable (colors auto-assigned to slices)",
                "Donut Chart": "🎨 Not applicable (colors auto-assigned to slices)",
                "Scatter Plot": "🎨 Categorical column (color-code points by groups)",
                "Box Plot": "🎨 Categorical column (separate colored boxes)",
                "Line Chart": "🎨 Categorical column (separate colored lines)",
                "Heatmap": "🎨 Not applicable (colors represent data intensity)",
                "Violin Plot": "🎨 Categorical column (separate colored violins)",
                "Histogram": "🎨 Categorical column (stacked/grouped bars)",
                "Sunburst Chart": "🎨 Categorical column (additional hierarchy level)"
            }
            
            if plot_type in ["Pie Chart", "Donut Chart", "Heatmap"]:
                st.info(f"🎨 Color: {color_help_texts[plot_type]}")
                color_col = None
            else:
                color_options = ["None"] + categorical_cols
                default_color_idx = color_options.index(default_color) if default_color and default_color in color_options else 0
                color_col = st.selectbox("Color Grouping:", color_options,
                                       index=default_color_idx,
                                       help=color_help_texts.get(plot_type, "Add color coding by category"))
                color_col = None if color_col == "None" else color_col
        
        # Clear template after use
        if template:
            if st.button("🔄 Clear Template", help="Reset to manual selection"):
                st.session_state['selected_template'] = None
                st.rerun()
        
        # Advanced customization options
        adv_col1, adv_col2, adv_col3 = st.columns(3)
        
        with adv_col1:
            # Dynamic help text for Size based on chart type
            if plot_type == "Scatter Plot":
                size_col = st.selectbox("Size by:", ["None"] + numeric_cols,
                                      help="📏 Numeric column required (larger values = bigger bubbles)")
                size_col = None if size_col == "None" else size_col
            else:
                if plot_type in ["Bar Chart", "Line Chart"]:
                    st.info("📏 Size: Fixed size for all elements")
                else:
                    st.info("📏 Size: Not applicable for this chart type")
                size_col = None
                
            # Animation disabled
            animate_col = None
        
        with adv_col2:
            # Visualization method selection
            viz_method = st.selectbox("Visualization Method:", 
                                     ["Python (Plotly)", "R (ggplot2)"],
                                     help="Python: Interactive charts | R: Static high-quality PNGs")
            
            chart_height = st.slider("Chart Height:", 400, 800, 500, 50,
                                   help="Adjust chart height in pixels")
        
        with adv_col3:
            # Color palette selection
            color_palette = st.selectbox("Color Palette:", 
                                       ["Default", "Viridis", "Plasma", "Set3", "Pastel", "Bold"],
                                       help="Choose color scheme")
            
            show_trendline = False
            if plot_type == "Scatter Plot":
                show_trendline = st.checkbox("Show Trendline", 
                                           help="Add regression line to scatter plot")
        
        # Professional chart generation section
        st.markdown("Visualization Output")
        
        col_gen1, col_gen2 = st.columns([4, 1])
        with col_gen2:
            generate_button = st.button("Generate Chart", type="primary", 
                                      help="Create your custom visualization")
            
            st.markdown("---")
            if st.button("Data Sample", help="Preview your dataset"):
                st.subheader("Data Preview")
                st.dataframe(df_filtered.head(10), width='stretch')
                st.info(f"Showing: {len(df_filtered)} rows | Total: {len(df)} rows | Columns: {len(df_filtered.columns)}")
            
            if st.button("Data Summary", help="Statistical overview"):
                st.subheader("Statistical Summary")
                st.write(df_filtered.describe())
        
        with col_gen1:
            if generate_button:
                try:
                    # Check visualization method
                    if viz_method == "R (ggplot2)":
                        st.info("📊 R-styled visualization with ggplot2 theme selected")
                        chart_theme = "ggplot2"
                    else:
                        chart_theme = "plotly_white"
                    
                    with st.spinner("Creating your visualization..."):
                        # Create enhanced chart with filtered data
                        fig = create_advanced_interactive_plots(
                            df_filtered, plot_type, x_col, y_col, color_col, size_col, 
                            animate_col, chart_theme, chart_height, color_palette, show_trendline
                        )
                        
                        if fig:
                            # Display differently based on method
                            if viz_method == "R (ggplot2)":
                                st.markdown("**🎨 R-styled Visualization (ggplot2 theme)**")
                            else:
                                st.markdown("**🐍 Python Interactive Visualization (Plotly)**")
                            
                            st.plotly_chart(fig, width='stretch', theme="streamlit")
                            
                            # Enhanced download options
                            col_dl1, col_dl2, col_dl3 = st.columns(3)
                            with col_dl1:
                                create_download_button(fig, f'custom_{plot_type.lower().replace(" ", "_")}', 
                                                      f'PNG Export')
                            with col_dl2:
                                # Chart data export
                                chart_data = get_chart_data(df, plot_type, x_col, y_col, color_col)
                                st.download_button(
                                    label="Data Export",
                                    data=chart_data.to_csv(index=False),
                                    file_name=f"chart_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv"
                                )
                            with col_dl3:
                                # Configuration export
                                config_data = {
                                    'chart_type': plot_type,
                                    'x_axis': x_col,
                                    'y_axis': y_col,
                                    'color': color_col,
                                    'visualization_method': viz_method,
                                    'height': chart_height
                                }
                                st.download_button(
                                    label="Config Export",
                                    data=str(config_data),
                                    file_name=f"chart_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                    mime="application/json"
                                )
                            
                            # R-specific option: Generate actual R PNG
                            if viz_method == "R (ggplot2)":
                                st.markdown("---")
                                st.markdown("### 🎨 Generate True R Visualization")
                                if st.button("📊 Generate High-Quality R PNG (requires R installation)", use_container_width=True):
                                    rscript_path = find_rscript()
                                    if rscript_path:
                                        with st.spinner("Generating R visualization..."):
                                            success, result = regenerate_r_visualizations()
                                            if success:
                                                st.success("✅ R visualizations generated successfully!")
                                                st.info(f"📁 Output saved to: {result}")
                                                
                                                # Show generated images
                                                output_dir = Path(result)
                                                png_files = list(output_dir.glob("*.png"))
                                                if png_files:
                                                    st.markdown("**Generated R Charts:**")
                                                    for png_file in png_files:
                                                        st.image(str(png_file), caption=png_file.name, use_container_width=True)
                                            else:
                                                st.error(f"❌ Failed to generate R visualizations: {result}")
                                    else:
                                        st.error("❌ R (Rscript) not found. Please install R from https://cran.r-project.org/")
                            
                            # Professional insights with enhanced analysis
                            insights = generate_advanced_chart_insights(df_filtered, plot_type, x_col, y_col, color_col)
                            create_interpretation_box(f"{plot_type} Professional Analysis", insights)
                            
                            # Additional statistical insights
                            if plot_type in ["Scatter Plot", "Box Plot", "Histogram"]:
                                stats_insights = generate_statistical_insights(df_filtered, plot_type, x_col, y_col)
                                create_interpretation_box("Statistical Insights", stats_insights)
                        else:
                            st.error("Could not generate chart. Please check your column selections and try again.")
                            
                except Exception as e:
                    st.error(f"Error creating visualization: {str(e)}")
                    st.info("Try selecting different columns or chart type")

def create_chart_comparison_section(df):
    """Create chart comparison interface for side-by-side analysis"""
    st.subheader("Chart Comparison Analysis")
    st.markdown("*Pre-configured perfect chart combinations for placement sentiment tracking project*")
    
    # Default comparison options optimized for placement data
    st.markdown("### Perfect Chart Combinations for Your Project")
    
    comparison_options = {
        "Placement Success Analysis": {
            "chart_a": {"type": "Donut Chart", "x": "Offer_Status", "y": None, "color": None, "description": "Clear offer status distribution"},
            "chart_b": {"type": "Bar Chart", "x": "Job_Domain", "y": None, "color": "Offer_Status", "description": "Domain-wise placement breakdown"}
        },
        "Salary & Sentiment Insights": {
            "chart_a": {"type": "Box Plot", "x": "Job_Domain", "y": "CTC_LPA", "color": None, "description": "CTC distribution by domain"},
            "chart_b": {"type": "Scatter Plot", "x": "CTC_LPA", "y": "Sentiment_Label", "color": "Job_Domain", "description": "Salary vs sentiment correlation"}
        },
        "Geographic & Emotional Analysis": {
            "chart_a": {"type": "Bar Chart", "x": "Job_Location", "y": None, "color": "Sentiment_Label", "description": "Location-wise sentiment distribution"},
            "chart_b": {"type": "Heatmap", "x": "Job_Domain", "y": "Emotion_Tag", "color": None, "description": "Domain-emotion relationship map"}
        },
        "Comprehensive Overview": {
            "chart_a": {"type": "Sunburst Chart", "x": "Job_Domain", "y": None, "color": "Offer_Status", "description": "Hierarchical domain-status view"},
            "chart_b": {"type": "Violin Plot", "x": "Sentiment_Label", "y": "CTC_LPA", "color": None, "description": "Detailed salary distribution by sentiment"}
        }
    }
    
    selected_comparison = st.selectbox(
        "Choose Perfect Comparison Set:",
        list(comparison_options.keys()),
        help="Pre-configured chart combinations optimized for placement analysis"
    )
    
    # Display selected configuration
    config = comparison_options[selected_comparison]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Chart A: Perfect for Analysis**")
        chart_a_config = config["chart_a"]
        st.info(f"**{chart_a_config['type']}**: {chart_a_config['description']}")
        st.markdown(f"- **Data**: {chart_a_config['x']}")
        if chart_a_config['y']:
            st.markdown(f"- **Y-axis**: {chart_a_config['y']}")
        if chart_a_config['color']:
            st.markdown(f"- **Color**: {chart_a_config['color']}")
        
        # Set default values
        chart_a_type = chart_a_config['type']
        x_col_a = chart_a_config['x']
        y_col_a = chart_a_config['y']
        color_a = chart_a_config['color']
        
    with col2:
        st.markdown("**Chart B: Complementary View**")
        chart_b_config = config["chart_b"]
        st.info(f"**{chart_b_config['type']}**: {chart_b_config['description']}")
        st.markdown(f"- **Data**: {chart_b_config['x']}")
        if chart_b_config['y']:
            st.markdown(f"- **Y-axis**: {chart_b_config['y']}")
        if chart_b_config['color']:
            st.markdown(f"- **Color**: {chart_b_config['color']}")
            
        # Set default values
        chart_b_type = chart_b_config['type']
        x_col_b = chart_b_config['x']
        y_col_b = chart_b_config['y']
        color_b = chart_b_config['color']
    
    # Show why these charts work well together
    st.markdown("### Why This Combination Works")
    combo_benefits = {
        "Placement Success Analysis": "Shows both overall success rates and domain-specific patterns, perfect for executive reporting.",
        "Salary & Sentiment Insights": "Combines statistical salary analysis with emotional feedback correlation for comprehensive insights.",
        "Geographic & Emotional Analysis": "Reveals location preferences and domain satisfaction patterns for strategic planning.",
        "Comprehensive Overview": "Provides hierarchical and detailed statistical views for complete data understanding."
    }
    st.info(combo_benefits[selected_comparison])
    
    # Professional styling options (simplified)
    with st.expander("Professional Styling Options", expanded=False):
        comp_col1, comp_col2 = st.columns(2)
        with comp_col1:
            viz_method_comp = st.selectbox("Visualization Method:", ["Python (Plotly)", "R (ggplot2)"], index=0)
        with comp_col2:
            palette = st.selectbox("Color Palette:", ["Set3", "Viridis", "Plasma"], index=0)
        height = 450  # Fixed professional height
        # Set theme based on visualization method
        theme = "plotly_white" if viz_method_comp == "Python (Plotly)" else "ggplot2"
    
    # Generate comparison (auto-generate on selection)
    st.markdown("### Professional Comparison Analysis")
    
    if True:  # Always generate for default configs
        try:
            with st.spinner("Creating comparison charts..."):
                st.markdown("### Side-by-Side Comparison")
                
                # Create both charts
                fig_a = create_advanced_interactive_plots(
                    df, chart_a_type, x_col_a, y_col_a, color_a, None, None, theme, height, palette, False
                )
                fig_b = create_advanced_interactive_plots(
                    df, chart_b_type, x_col_b, y_col_b, color_b, None, None, theme, height, palette, False
                )
                
                if fig_a and fig_b:
                    # Display charts side by side
                    chart_col1, chart_col2 = st.columns(2)
                    
                    with chart_col1:
                        st.markdown(f"**Chart A: {chart_a_type}**")
                        st.plotly_chart(fig_a, width='stretch', key="chart_a_display")
                        
                        # Download options for Chart A
                        download_col1, download_col2 = st.columns(2)
                        with download_col1:
                            create_download_button(fig_a, f'comparison_a_{chart_a_type.lower().replace(" ", "_")}', 'Download Chart A')
                        with download_col2:
                            chart_data_a = get_chart_data(df, chart_a_type, x_col_a, y_col_a, color_a)
                            st.download_button(
                                label="Data A",
                                data=chart_data_a.to_csv(index=False),
                                file_name=f"chart_a_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                    
                    with chart_col2:
                        st.markdown(f"**Chart B: {chart_b_type}**")
                        st.plotly_chart(fig_b, width='stretch', key="chart_b_display")
                        
                        # Download options for Chart B
                        download_col3, download_col4 = st.columns(2)
                        with download_col3:
                            create_download_button(fig_b, f'comparison_b_{chart_b_type.lower().replace(" ", "_")}', 'Download Chart B')
                        with download_col4:
                            chart_data_b = get_chart_data(df, chart_b_type, x_col_b, y_col_b, color_b)
                            st.download_button(
                                label="Data B",
                                data=chart_data_b.to_csv(index=False),
                                file_name=f"chart_b_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                    
                    # Comparison analysis
                    st.markdown("### Comparison Analysis")
                    
                    analysis_col1, analysis_col2 = st.columns(2)
                    
                    with analysis_col1:
                        insights_a = generate_advanced_chart_insights(df, chart_a_type, x_col_a, y_col_a, color_a)
                        create_interpretation_box(f"Chart A Analysis: {chart_a_type}", insights_a)
                        
                        # Chart effectiveness rating
                        st.markdown("**Chart A Effectiveness:**")
                        effectiveness_a = get_chart_effectiveness(chart_a_type, x_col_a, y_col_a, color_a)
                        st.markdown(f"- **Clarity**: {effectiveness_a['clarity']}/5 ⭐")
                        st.markdown(f"- **Information Density**: {effectiveness_a['info_density']}/5 ⭐")
                        st.markdown(f"- **Visual Appeal**: {effectiveness_a['visual_appeal']}/5 ⭐")
                        
                    with analysis_col2:
                        insights_b = generate_advanced_chart_insights(df, chart_b_type, x_col_b, y_col_b, color_b)
                        create_interpretation_box(f"Chart B Analysis: {chart_b_type}", insights_b)
                        
                        # Chart effectiveness rating
                        st.markdown("**Chart B Effectiveness:**")
                        effectiveness_b = get_chart_effectiveness(chart_b_type, x_col_b, y_col_b, color_b)
                        st.markdown(f"- **Clarity**: {effectiveness_b['clarity']}/5 ⭐")
                        st.markdown(f"- **Information Density**: {effectiveness_b['info_density']}/5 ⭐")
                        st.markdown(f"- **Visual Appeal**: {effectiveness_b['visual_appeal']}/5 ⭐")
                    
                    # Overall recommendation for placement project
                    st.markdown("### Professional Recommendation for Placement Analysis")
                    recommendation = generate_placement_specific_recommendation(
                        selected_comparison, chart_a_type, chart_b_type, effectiveness_a, effectiveness_b
                    )
                    create_interpretation_box("Perfect Charts for Your Placement Project", recommendation)
                    
                    # Export comparison report
                    st.markdown("### Export Comparison Report")
                    comparison_report = generate_comparison_report(
                        chart_a_type, chart_b_type, insights_a, insights_b, 
                        effectiveness_a, effectiveness_b, recommendation
                    )
                    st.download_button(
                        label="Download Comparison Report",
                        data=comparison_report,
                        file_name=f"chart_comparison_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
                    
                else:
                    st.error("Unable to generate one or both charts. Please check your configurations.")
                    
        except Exception as e:
            st.error(f"Error creating comparison: {str(e)}")


def get_chart_effectiveness(chart_type, x_col, y_col, color_col):
    """Rate chart effectiveness on different criteria"""
    effectiveness = {"clarity": 3, "info_density": 3, "visual_appeal": 3}
    
    # Chart type specific ratings
    ratings = {
        "Bar Chart": {"clarity": 5, "info_density": 3, "visual_appeal": 4},
        "Pie Chart": {"clarity": 4, "info_density": 2, "visual_appeal": 4},
        "Donut Chart": {"clarity": 4, "info_density": 3, "visual_appeal": 5},
        "Box Plot": {"clarity": 3, "info_density": 5, "visual_appeal": 3},
        "Scatter Plot": {"clarity": 4, "info_density": 4, "visual_appeal": 4},
        "Line Chart": {"clarity": 5, "info_density": 3, "visual_appeal": 4},
        "Heatmap": {"clarity": 3, "info_density": 5, "visual_appeal": 4},
        "Violin Plot": {"clarity": 2, "info_density": 5, "visual_appeal": 3},
        "Histogram": {"clarity": 4, "info_density": 3, "visual_appeal": 3},
        "Sunburst Chart": {"clarity": 3, "info_density": 4, "visual_appeal": 5}
    }
    
    if chart_type in ratings:
        effectiveness.update(ratings[chart_type])
    
    # Bonus points for color coding
    if color_col:
        effectiveness["info_density"] = min(5, effectiveness["info_density"] + 1)
        effectiveness["visual_appeal"] = min(5, effectiveness["visual_appeal"] + 1)
    
    return effectiveness

def generate_placement_specific_recommendation(comparison_set, chart_a_type, chart_b_type, eff_a, eff_b):
    """Generate placement project specific recommendation"""
    placement_insights = {
        "Placement Success Analysis": {
            "use_case": "Perfect for stakeholder presentations and success reporting",
            "strength": "Shows both overall success metrics and domain-wise performance breakdown",
            "best_for": "Board presentations, annual reports, and strategic planning meetings"
        },
        "Salary & Sentiment Insights": {
            "use_case": "Ideal for understanding student satisfaction and market trends", 
            "strength": "Combines quantitative salary data with qualitative sentiment analysis",
            "best_for": "Career counseling insights, curriculum planning, and industry partnerships"
        },
        "Geographic & Emotional Analysis": {
            "use_case": "Essential for campus placement strategy and student guidance",
            "strength": "Reveals location preferences and emotional responses to different domains",
            "best_for": "Placement strategy, student counseling, and industry relationship management"
        },
        "Comprehensive Overview": {
            "use_case": "Complete analytical view for detailed research and reporting",
            "strength": "Provides both hierarchical overview and statistical depth",
            "best_for": "Academic research, detailed analysis reports, and comprehensive documentation"
        }
    }
    
    insight = placement_insights[comparison_set]
    score_a = sum(eff_a.values())
    score_b = sum(eff_b.values())
    combined_score = (score_a + score_b) / 2
    
    recommendation = f"""
**Perfect Combination for Placement Analysis**: These charts are specifically optimized for your placement sentiment tracking project.

**Use Case**: {insight['use_case']}

**Key Strength**: {insight['strength']}

**Best Applied For**: {insight['best_for']}

**Effectiveness Rating**: {combined_score:.1f}/15 (Professional Grade)

**Project Impact**: This combination provides the ideal balance of executive-level overview and analytical depth needed for comprehensive placement analysis. Use Chart A for high-level reporting and Chart B for detailed insights and decision-making support.
"""
    return recommendation

def generate_comparison_recommendation(chart_a_type, chart_b_type, eff_a, eff_b, x_a, y_a, x_b, y_b):
    """Generate professional recommendation based on comparison"""
    score_a = sum(eff_a.values())
    score_b = sum(eff_b.values())
    
    if score_a > score_b:
        winner = f"Chart A ({chart_a_type})"
        reason = f"Higher overall effectiveness score ({score_a}/15 vs {score_b}/15)"
    elif score_b > score_a:
        winner = f"Chart B ({chart_b_type})"
        reason = f"Higher overall effectiveness score ({score_b}/15 vs {score_a}/15)"
    else:
        winner = "Both charts are equally effective"
        reason = f"Same effectiveness score ({score_a}/15)"
    
    project_context = ""
    if score_a >= 12 or score_b >= 12:
        project_context = " This chart combination provides excellent clarity and visual impact for professional presentations."
    elif score_a >= 9 or score_b >= 9:
        project_context = " This chart is well-suited for analytical reports and data exploration."
    else:
        project_context = " Consider additional customization to enhance visual clarity."
    
    return f"**Recommended Choice**: {winner}. {reason}.{project_context} Both visualizations effectively communicate the data story, but the recommended choice offers better balance of clarity, information density, and visual appeal for your project needs."

def generate_comparison_report(chart_a, chart_b, insights_a, insights_b, eff_a, eff_b, recommendation):
    """Generate detailed comparison report"""
    report = f"""CHART COMPARISON REPORT
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

=== CHART CONFIGURATIONS ===

Chart A: {chart_a}
Analysis: {insights_a}
Effectiveness Ratings:
- Clarity: {eff_a['clarity']}/5
- Information Density: {eff_a['info_density']}/5
- Visual Appeal: {eff_a['visual_appeal']}/5
Total Score: {sum(eff_a.values())}/15

Chart B: {chart_b}
Analysis: {insights_b}
Effectiveness Ratings:
- Clarity: {eff_b['clarity']}/5
- Information Density: {eff_b['info_density']}/5
- Visual Appeal: {eff_b['visual_appeal']}/5
Total Score: {sum(eff_b.values())}/15

=== PROFESSIONAL RECOMMENDATION ===
{recommendation}

=== PROJECT SUITABILITY ===
Chart A is best for: {"Executive presentations, clear messaging" if sum(eff_a.values()) >= 12 else "Detailed analysis, data exploration" if sum(eff_a.values()) >= 9 else "Basic data display"}
Chart B is best for: {"Executive presentations, clear messaging" if sum(eff_b.values()) >= 12 else "Detailed analysis, data exploration" if sum(eff_b.values()) >= 9 else "Basic data display"}

This report provides professional guidance for selecting the most appropriate visualization for your placement sentiment tracking project.
"""
    return report

def get_plot_description(plot_type):
    """Get enhanced description for each plot type"""
    descriptions = {
        "Bar Chart": "Perfect for comparing categories like job domains, locations, and offer status distributions",
        "Pie Chart": "Ideal for showing proportions of sentiment distribution and offer status", 
        "Donut Chart": "Modern alternative to pie charts with better readability and central space for totals",
        "Box Plot": "Excellent for analyzing CTC distributions across domains, locations, or sentiment groups",
        "Scatter Plot": "Shows relationships between numeric variables like CTC vs other factors with color coding",
        "Line Chart": "Perfect for trends over time or ordered categories with connected data points",
        "Heatmap": "Visualizes correlations and patterns between two categorical variables",
        "Violin Plot": "Combines box plot with distribution shape for detailed statistical analysis",
        "Histogram": "Shows frequency distribution of numeric data with customizable bins",
        "Sunburst Chart": "Hierarchical data visualization showing nested categorical relationships"
    }
    return descriptions.get(plot_type, "Advanced interactive visualization for comprehensive placement data analysis")

def create_advanced_interactive_plots(df, plot_type, x_col, y_col, color_col, size_col, animate_col, theme, height, palette, trendline):
    """Create advanced interactive plots with professional styling"""
    try:
        # Color palette mapping
        color_maps = {
            "Viridis": px.colors.sequential.Viridis,
            "Plasma": px.colors.sequential.Plasma, 
            "Set3": px.colors.qualitative.Set3,
            "Pastel": px.colors.qualitative.Pastel,
            "Bold": px.colors.qualitative.Bold
        }
        color_palette = color_maps.get(palette, None)
        
        # Data type validation
        def is_numeric_column(col):
            return col in df.select_dtypes(include=[np.number]).columns
        
        def is_categorical_column(col):
            return col in df.select_dtypes(include=['object']).columns
        
        # Validate column types for specific chart requirements
        if plot_type in ["Scatter Plot", "Box Plot", "Violin Plot"] and y_col:
            if not is_numeric_column(y_col):
                st.error(f"Chart type '{plot_type}' requires a numeric Y-axis column. '{y_col}' is not numeric.")
                return None
                
        if plot_type == "Line Chart" and y_col:
            if not is_numeric_column(y_col):
                st.error(f"Line charts require a numeric Y-axis column. '{y_col}' is not numeric.")
                return None
                
        if plot_type == "Histogram" and x_col:
            if not is_numeric_column(x_col) and not is_categorical_column(x_col):
                st.error(f"Cannot create histogram for column '{x_col}'. Column type not supported.")
                return None
        
        fig = None
        
        if plot_type == "Bar Chart":
            # Smart bar chart creation based on data type
            if is_categorical_column(x_col):
                # Categorical data - show counts
                if color_col:
                    fig = px.histogram(df, x=x_col, color=color_col,
                                     color_discrete_sequence=color_palette,
                                     title=f"Bar Chart: {x_col} Distribution" + (f" by {color_col}" if color_col else ""))
                else:
                    fig = px.histogram(df, x=x_col,
                                     color_discrete_sequence=color_palette,
                                     title=f"Bar Chart: {x_col} Distribution")
            else:
                # Numeric data - show values directly
                fig = px.bar(df, x=x_col, y=x_col, color=color_col,
                           color_discrete_sequence=color_palette,
                           title=f"Bar Chart: {x_col} Values" + (f" by {color_col}" if color_col else ""))
            
        elif plot_type == "Pie Chart":
            value_counts = df[x_col].value_counts()
            fig = px.pie(values=value_counts.values, names=value_counts.index,
                        color_discrete_sequence=color_palette,
                        title=f"Pie Chart: {x_col} Distribution")
            
        elif plot_type == "Donut Chart":
            value_counts = df[x_col].value_counts()
            fig = go.Figure(data=[go.Pie(
                labels=value_counts.index,
                values=value_counts.values,
                hole=0.4,
                textinfo="label+percent",
                marker=dict(colors=color_palette or px.colors.qualitative.Set3)
            )])
            fig.update_layout(title=f"Donut Chart: {x_col} Distribution")
            
        elif plot_type == "Scatter Plot":
            # Ensure both axes are numeric for scatter plots
            if not is_numeric_column(x_col):
                st.error(f"Scatter plots require numeric X-axis. '{x_col}' is not numeric. Please select a numeric column.")
                return None
            if not is_numeric_column(y_col):
                st.error(f"Scatter plots require numeric Y-axis. '{y_col}' is not numeric. Please select a numeric column.")
                return None
                
            # Create scatter plot with proper parameters
            scatter_params = {
                'data_frame': df,
                'x': x_col,
                'y': y_col,
                'title': f"Scatter Plot: {x_col} vs {y_col}"
            }
            
            # Add optional parameters only if they exist
            if color_col:
                scatter_params['color'] = color_col
                if is_categorical_column(color_col):
                    scatter_params['color_discrete_sequence'] = color_palette
                else:
                    scatter_params['color_continuous_scale'] = palette.lower() if palette != "Default" else "viridis"
            
            if size_col:
                scatter_params['size'] = size_col
                scatter_params['size_max'] = 20
                
            if animate_col:
                scatter_params['animation_frame'] = animate_col
                
            scatter_params['hover_data'] = [col for col in df.columns if col not in [x_col, y_col]]
            
            if trendline:
                scatter_params['trendline'] = "ols"
                scatter_params['title'] += " (with trendline)"
                
            fig = px.scatter(**scatter_params)
                
        elif plot_type == "Box Plot":
            fig = px.box(df, x=x_col, y=y_col, color=color_col,
                        color_discrete_sequence=color_palette,
                        title=f"Box Plot: {y_col} by {x_col}")
            
        elif plot_type == "Line Chart":
            # Validate Y-axis is numeric for line charts
            if y_col and not is_numeric_column(y_col):
                st.error(f"Line charts require numeric Y-axis. '{y_col}' is not numeric. Please select a numeric column.")
                return None
                
            # Smart line chart creation
            line_params = {
                'data_frame': df,
                'x': x_col,
                'y': y_col,
                'title': f"Line Chart: {y_col} over {x_col}"
            }
            
            if color_col:
                line_params['color'] = color_col
                line_params['color_discrete_sequence'] = color_palette
                fig = px.line(**line_params)
            else:
                # Group by x_col and aggregate y_col
                if is_categorical_column(x_col):
                    grouped = df.groupby(x_col)[y_col].mean().reset_index()
                    grouped = grouped.sort_values(y_col)  # Sort by values for better visualization
                else:
                    grouped = df.sort_values(x_col)  # Keep original order for numeric x
                    
                fig = px.line(grouped, x=x_col, y=y_col,
                             title=f"Line Chart: {y_col} over {x_col}" + (" (averaged)" if is_categorical_column(x_col) else ""))
                             
            # Add markers for better visibility
            fig.update_traces(mode='lines+markers')
                
        elif plot_type == "Heatmap":
            if y_col:
                try:
                    # Create cross-tabulation for heatmap
                    heatmap_data = df.groupby([x_col, y_col]).size().unstack(fill_value=0)
                    
                    # Ensure we have data to plot
                    if heatmap_data.empty or heatmap_data.shape[0] == 0 or heatmap_data.shape[1] == 0:
                        st.error(f"Not enough data combinations between '{x_col}' and '{y_col}' to create heatmap.")
                        return None
                        
                    fig = px.imshow(heatmap_data.values, 
                                   x=heatmap_data.columns, 
                                   y=heatmap_data.index,
                                   color_continuous_scale=palette.lower() if palette != "Default" else "viridis",
                                   title=f"Heatmap: Frequency of {x_col} vs {y_col}",
                                   labels={'color': 'Count'},
                                   aspect='auto')
                    
                    # Add text annotations for better readability
                    fig.update_traces(text=heatmap_data.values, texttemplate="%{text}", textfont={"size": 10})
                    
                except Exception as e:
                    st.error(f"Cannot create heatmap: {str(e)}")
                    return None
            else:
                st.error("Heatmap requires both X and Y categorical columns.")
                return None
                
        elif plot_type == "Violin Plot":
            fig = px.violin(df, x=x_col, y=y_col, color=color_col, box=True,
                           color_discrete_sequence=color_palette,
                           title=f"Violin Plot: {y_col} by {x_col}")
            
        elif plot_type == "Histogram":
            # For histograms, prefer numeric columns but allow categorical
            if is_numeric_column(x_col):
                fig = px.histogram(df, x=x_col, color=color_col, 
                                  color_discrete_sequence=color_palette,
                                  title=f"Histogram: {x_col} Distribution")
            elif is_categorical_column(x_col):
                # For categorical data, create a count histogram
                fig = px.histogram(df, x=x_col, color=color_col,
                                  color_discrete_sequence=color_palette,
                                  title=f"Count Distribution: {x_col}")
            else:
                st.error(f"Cannot create histogram for '{x_col}'. Column must be numeric or categorical.")
                return None
            
        elif plot_type == "Sunburst Chart":
            try:
                if color_col:
                    # Multi-level sunburst
                    sunburst_data = df.groupby([x_col, color_col]).size().reset_index(name='count')
                    if sunburst_data.empty:
                        st.error(f"No data combinations found between '{x_col}' and '{color_col}'")
                        return None
                    fig = px.sunburst(sunburst_data, path=[x_col, color_col], values='count',
                                     title=f"Sunburst: {x_col} → {color_col}",
                                     color_discrete_sequence=color_palette)
                else:
                    # Single-level sunburst
                    value_counts = df[x_col].value_counts().reset_index()
                    value_counts.columns = ['category', 'count']
                    if value_counts.empty:
                        st.error(f"No data found in column '{x_col}'")
                        return None
                    fig = px.sunburst(value_counts, path=['category'], values='count',
                                     title=f"Sunburst: {x_col} Distribution",
                                     color_discrete_sequence=color_palette)
            except Exception as e:
                st.error(f"Cannot create sunburst chart: {str(e)}")
                return None
        
        if fig:
            # Enhanced layout with better styling
            fig.update_layout(
                template=theme,
                height=height,
                font=dict(size=12),
                title_font_size=16,
                showlegend=True,
                hovermode='closest',
                margin=dict(l=50, r=50, t=80, b=50),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            
            # Chart-specific styling improvements
            if plot_type in ["Bar Chart", "Histogram"]:
                fig.update_traces(marker_line_width=1, marker_line_color='white')
            elif plot_type == "Scatter Plot":
                fig.update_traces(marker=dict(size=8, line=dict(width=1, color='white')))
            elif plot_type in ["Line Chart"]:
                fig.update_traces(line=dict(width=3))
            elif plot_type in ["Box Plot", "Violin Plot"]:
                fig.update_traces(marker=dict(size=4))
                
            # Improve axis labels
            if x_col:
                fig.update_xaxes(title_text=x_col.replace('_', ' ').title(), showgrid=True, gridwidth=1, gridcolor='lightgray')
            if y_col:
                fig.update_yaxes(title_text=y_col.replace('_', ' ').title(), showgrid=True, gridwidth=1, gridcolor='lightgray')
                
        return fig
        
    except Exception as e:
        st.error(f"Error creating chart: {str(e)}")
        return None

def get_chart_data(df, plot_type, x_col, y_col, color_col):
    """Extract data used in the chart for export"""
    if plot_type in ["Bar Chart", "Pie Chart", "Donut Chart"]:
        return df[[x_col] + ([color_col] if color_col else [])].dropna()
    elif plot_type in ["Scatter Plot", "Box Plot", "Line Chart", "Violin Plot"]:
        cols = [x_col, y_col] + ([color_col] if color_col else [])
        return df[cols].dropna()
    elif plot_type == "Heatmap" and y_col:
        return df[[x_col, y_col]].dropna()
    elif plot_type == "Histogram":
        return df[[x_col] + ([color_col] if color_col else [])].dropna()
    else:
        return df[[x_col]].dropna()

def generate_advanced_chart_insights(df, plot_type, x_col, y_col, color_col):
    """Generate comprehensive insights for charts"""
    try:
        insights = []
        
        if plot_type == "Bar Chart":
            top_category = df[x_col].value_counts().index[0]
            top_count = df[x_col].value_counts().iloc[0]
            total = len(df)
            percentage = (top_count / total) * 100
            insights.append(f"'{top_category}' is the dominant category with {top_count} occurrences ({percentage:.1f}% of total data).")
            
        elif plot_type in ["Pie Chart", "Donut Chart"]:
            categories = df[x_col].value_counts()
            diversity = len(categories)
            top_3 = categories.head(3)
            top_3_pct = (top_3.sum() / len(df)) * 100
            insights.append(f"Data shows {diversity} distinct categories. Top 3 categories represent {top_3_pct:.1f}% of all data.")
            
        elif plot_type == "Scatter Plot" and y_col:
            correlation = df[x_col].corr(df[y_col]) if df[x_col].dtype in ['int64', 'float64'] else 0
            if abs(correlation) > 0.7:
                insights.append(f"Strong {'positive' if correlation > 0 else 'negative'} correlation ({correlation:.3f}) between {x_col} and {y_col}.")
            elif abs(correlation) > 0.3:
                insights.append(f"Moderate {'positive' if correlation > 0 else 'negative'} correlation ({correlation:.3f}) between {x_col} and {y_col}.")
            else:
                insights.append(f"Weak correlation ({correlation:.3f}) suggests {x_col} and {y_col} are relatively independent.")
                
        elif plot_type == "Box Plot" and y_col:
            mean_val = df[y_col].mean()
            median_val = df[y_col].median()
            std_val = df[y_col].std()
            insights.append(f"Average {y_col}: {mean_val:.2f}, Median: {median_val:.2f}, Std Dev: {std_val:.2f}. ")
            if abs(mean_val - median_val) > std_val * 0.5:
                insights.append("Distribution appears skewed - consider investigating outliers.")
                
        elif plot_type == "Heatmap" and y_col:
            cross_tab = pd.crosstab(df[x_col], df[y_col])
            max_combo = cross_tab.stack().idxmax()
            max_val = cross_tab.stack().max()
            insights.append(f"Strongest association: '{max_combo[0]}' and '{max_combo[1]}' with {max_val} occurrences.")
            
        elif plot_type == "Histogram":
            mean_val = df[x_col].mean() if df[x_col].dtype in ['int64', 'float64'] else "N/A"
            unique_vals = df[x_col].nunique()
            if isinstance(mean_val, (int, float)):
                insights.append(f"Distribution centered around {mean_val:.2f} with {unique_vals} unique values.")
            else:
                insights.append(f"Categorical data with {unique_vals} unique categories.")
        
        if color_col:
            color_categories = df[color_col].nunique()
            insights.append(f"Data segmented by {color_col} showing {color_categories} distinct groups.")
            
        return " ".join(insights) if insights else f"Professional {plot_type.lower()} visualization of {x_col} data with enhanced interactivity."
        
    except Exception as e:
        return f"Chart analysis completed. Explore the interactive features for deeper insights."

def generate_statistical_insights(df, plot_type, x_col, y_col):
    """Generate detailed statistical insights"""
    try:
        if plot_type == "Scatter Plot" and y_col and df[x_col].dtype in ['int64', 'float64'] and df[y_col].dtype in ['int64', 'float64']:
            # Simple correlation without scipy for now
            correlation = df[x_col].corr(df[y_col])
            return f"Correlation coefficient: {correlation:.3f}. {'Strong' if abs(correlation) > 0.7 else 'Moderate' if abs(correlation) > 0.3 else 'Weak'} {'positive' if correlation > 0 else 'negative'} relationship detected."
        elif plot_type == "Box Plot" and y_col:
            q1 = df[y_col].quantile(0.25)
            q3 = df[y_col].quantile(0.75)
            iqr = q3 - q1
            outliers = df[(df[y_col] < q1 - 1.5*iqr) | (df[y_col] > q3 + 1.5*iqr)]
            return f"Quartiles: Q1={q1:.2f}, Q3={q3:.2f}, IQR={iqr:.2f}. Detected {len(outliers)} potential outliers ({len(outliers)/len(df)*100:.1f}% of data)."
        elif plot_type == "Histogram" and df[x_col].dtype in ['int64', 'float64']:
            skewness = df[x_col].skew()
            skew_desc = "right-skewed" if skewness > 0.5 else "left-skewed" if skewness < -0.5 else "approximately symmetric"
            return f"Distribution is {skew_desc} (skewness: {skewness:.3f}). Standard deviation: {df[x_col].std():.3f}."
        else:
            return "Statistical analysis available for numeric data relationships."
    except:
        return "Advanced statistical metrics can be calculated for numeric variables."

def create_interactive_plots(df, plot_type, x_col, y_col, color_col, size_col=None):
    """Create interactive plots (legacy function for compatibility)"""
    return create_advanced_interactive_plots(df, plot_type, x_col, y_col, color_col, size_col, None, "plotly_white", 500, "Default", False)

def generate_chart_insights(df, plot_type, x_col, y_col, color_col):
    """Generate automated insights for the created chart"""
    insights = []
    
    if plot_type == "Scatter Plot" and y_col:
        correlation = df[x_col].corr(df[y_col]) if df[x_col].dtype in ['int64', 'float64'] and df[y_col].dtype in ['int64', 'float64'] else None
        if correlation:
            strength = "strong" if abs(correlation) > 0.7 else "moderate" if abs(correlation) > 0.3 else "weak"
            direction = "positive" if correlation > 0 else "negative"
            insights.append(f"**Correlation**: {strength} {direction} relationship (r={correlation:.3f})")
    
    if x_col in df.columns:
        unique_count = df[x_col].nunique()
        insights.append(f"**{x_col}**: {unique_count} unique values")
        
        if df[x_col].dtype == 'object':
            mode_values = df[x_col].mode()
            if not mode_values.empty:
                top_category = mode_values.iloc[0]
                count = df[x_col].value_counts().iloc[0]
                percentage = (count / len(df)) * 100
                insights.append(f"**Most common {x_col}**: {top_category} ({count} records, {percentage:.1f}%)")
    
    if y_col and y_col in df.columns and df[y_col].dtype in ['int64', 'float64']:
        mean_val = df[y_col].mean()
        std_val = df[y_col].std()
        insights.append(f"**{y_col}**: Mean = {mean_val:.2f}, Std = {std_val:.2f}")
    
    if color_col and color_col in df.columns:
        color_groups = df[color_col].nunique()
        insights.append(f"**Color grouping**: {color_groups} different {color_col} categories")
    
    return " • ".join(insights) if insights else "Explore the interactive chart above for detailed insights!"



def find_rscript():
    """Find Rscript executable for R visualizations"""
    # Try common locations
    rscript = shutil.which('Rscript') or shutil.which('Rscript.exe')
    if rscript:
        return rscript
    
    # Try Program Files locations
    r_paths = [
        Path(r"C:/Program Files/R"),
        Path(r"C:/Program Files (x86)/R")
    ]
    
    for r_path in r_paths:
        if r_path.exists():
            for r_version in r_path.glob('R-*'):
                candidates = [
                    r_version / 'bin' / 'x64' / 'Rscript.exe',
                    r_version / 'bin' / 'Rscript.exe'
                ]
                for candidate in candidates:
                    if candidate.exists():
                        return str(candidate)
    return None

def regenerate_r_visualizations(data_file=None, output_dir=None):
    """Regenerate R visualizations"""
    try:
        rscript_path = find_rscript()
        if not rscript_path:
            st.error("❌ Rscript not found. Please install R from https://cran.r-project.org/")
            return False, "Rscript executable not found"
        
        # Use defaults if not provided
        if data_file is None:
            data_file = Path(__file__).parent.parent / "data" / "placement_cleaned_for_R.csv"
        else:
            data_file = Path(data_file)
            
        if output_dir is None:
            output_dir = Path(__file__).parent / "r_output"
        else:
            output_dir = Path(output_dir)
        
        r_script = Path(__file__).parent / "visualize.R"
        
        if not r_script.exists():
            return False, f"R script not found: {r_script}"
            
        if not data_file.exists():
            return False, f"Data file not found: {data_file}"
        
        # Create output directory
        output_dir.mkdir(exist_ok=True, parents=True)
        
        # Run R script
        cmd = [rscript_path, str(r_script), str(data_file), str(output_dir)]
        
        with st.spinner("🔄 Running R visualization generation..."):
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            st.success("✅ R visualizations generated successfully!")
            return True, output_dir
        else:
            error_msg = result.stderr if result.stderr else "Unknown error"
            st.error(f"❌ R script failed: {error_msg}")
            return False, error_msg
        
    except subprocess.TimeoutExpired:
        st.error("❌ R script execution timed out (>60s)")
        return False, "Timeout"
    except Exception as e:
        st.error(f"❌ Error running R script: {str(e)}")
        return False, str(e)


def create_interpretation_box(title, insights):
    """Create an interpretation box with insights"""
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1rem;
            border-radius: 10px;
            margin: 1rem 0;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        ">
            <h4 style="margin: 0 0 0.5rem 0; color: white;">Analysis: {title}</h4>
            <p style="margin: 0; font-size: 14px; line-height: 1.4;">{insights}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def create_download_button(fig, filename, button_text):
    """Create enhanced download button for chart export with multiple formats"""
    try:
        # Create download options
        download_col1, download_col2, download_col3 = st.columns(3)
        
        with download_col1:
            # PNG download
            img_bytes_png = fig.to_image(format="png", width=1200, height=800, scale=2)
            st.download_button(
                label="📸 PNG Image",
                data=img_bytes_png,
                file_name=f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                mime="image/png",
                help="High-quality PNG image"
            )
            
        with download_col2:
            # HTML download
            html_string = fig.to_html(include_plotlyjs='cdn')
            st.download_button(
                label="🌐 Interactive HTML",
                data=html_string.encode(),
                file_name=f"{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                help="Interactive chart for web"
            )
            
        with download_col3:
            # JSON data download
            fig_json = fig.to_json()
            st.download_button(
                label="💾 Chart Data",
                data=fig_json,
                file_name=f"{filename}_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                help="Chart configuration and data"
            )
            
    except Exception as e:
        st.error(f"❌ Error creating download options: {str(e)}")
        # Fallback simple download
        try:
            img_bytes = fig.to_image(format="png", width=800, height=600)
            st.download_button(
                label=f"📥 {button_text}",
                data=img_bytes,
                file_name=f"{filename}_simple.png",
                mime="image/png"
            )
        except:
            st.warning("⚠️ Download functionality temporarily unavailable")

def create_donut_chart(df, column, title):
    """Create animated donut chart"""
    value_counts = df[column].value_counts()
    
    fig = go.Figure(data=[go.Pie(
        labels=value_counts.index,
        values=value_counts.values,
        hole=0.4,
        textinfo="label+percent",
        textposition="outside",
        marker=dict(
            colors=px.colors.qualitative.Set3,
            line=dict(color='#FFFFFF', width=2)
        ),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>"
    )])
    
    fig.update_layout(
        title=dict(text=title, x=0.5, font=dict(size=18, color='#1f77b4')),
        showlegend=True,
        height=500,
        template="plotly_white",
        annotations=[dict(text=f"Total<br>{len(df)}", x=0.5, y=0.5, font_size=16, showarrow=False)]
    )
    
    return fig



if __name__ == "__main__":
    main()
