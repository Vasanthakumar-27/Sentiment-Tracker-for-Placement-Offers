#!/usr/bin/env python3
"""
Simple launcher for the Placement Sentiment Tracker Dashboard
"""
import subprocess
import sys
import os
from pathlib import Path

def main():
    print("=" * 60)
    print("PLACEMENT SENTIMENT TRACKER")
    print("=" * 60)
    
    # Set working directory to project root
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    # Find Python executable
    venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    if venv_python.exists():
        python_cmd = str(venv_python)
        print(f"Using virtual environment: {python_cmd}")
    else:
        python_cmd = sys.executable
        print(f"Using system Python: {python_cmd}")
    
    # Check if data exists
    data_file = project_root / "data" / "placement_cleaned_for_R.csv"
    if not data_file.exists():
        print("Data file not found. Running data cleaning...")
        clean_script = project_root / "utils" / "clean_data.py"
        if clean_script.exists():
            subprocess.run([python_cmd, str(clean_script)])
        else:
            print("Data cleaning script not found!")
            return
    
    # Launch dashboard
    dashboard_script = project_root / "app" / "main_dashboard.py"
    if dashboard_script.exists():
        print("Starting dashboard...")
        print("Dashboard will be available at: http://localhost:8502")
        print("Press Ctrl+C to stop")
        print("-" * 60)
        
        cmd = [python_cmd, "-m", "streamlit", "run", str(dashboard_script), "--server.port", "8502"]
        subprocess.run(cmd)
    else:
        print("Dashboard script not found!")

if __name__ == "__main__":
    main()