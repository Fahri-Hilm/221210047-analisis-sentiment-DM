import sys
import os
import pandas as pd
import pathlib

# Add dash_dashboard to path to mimic app structure
sys.path.append(os.path.abspath("dash_dashboard"))

from dash_dashboard.utils.data_loader import load_data, get_summary_metrics

try:
    print("Attempting to load data...")
    df = load_data()
    print(f"Data loaded successfully. Shape: {df.shape}")
    print("Sample data:")
    print(df[['final_sentiment', 'emotion', 'ensemble_confidence']].head())
    
    metrics = get_summary_metrics(df)
    print("Metrics:", metrics)
    
except Exception as e:
    print(f"FAILED to load data: {e}")
    import traceback
    traceback.print_exc()
