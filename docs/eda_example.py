import os
import pandas as pd
import numpy as np
import sys

# Add backend to path to import ExploratoryDataAnalysis
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.eda import ExploratoryDataAnalysis

def main():
    print("Generating sample data...")
    dates = pd.date_range(start='2022-01-01', periods=365, freq='D')
    np.random.seed(42)
    
    # Create a realistic-looking dataset
    sales = 100 + 20 * np.sin(np.linspace(0, 4*np.pi, 365)) + np.random.normal(0, 10, 365) # Seasonality
    sales += np.linspace(0, 50, 365) # Upward trend
    
    df = pd.DataFrame({
        'Date': dates,
        'Daily_Sales': sales,
        'Ad_Spend': sales * 0.4 + np.random.normal(0, 5, 365),
        'Website_Visits': sales * 15 + np.random.normal(0, 100, 365),
        'Product_Category': np.random.choice(['Tech', 'Home', 'Apparel'], 365, p=[0.6, 0.3, 0.1])
    })
    
    # Introduce some data quality issues
    df.loc[100:105, 'Daily_Sales'] = np.nan
    df.loc[200, 'Daily_Sales'] = 5000 # Massive outlier
    
    print("Initializing EDA...")
    eda = ExploratoryDataAnalysis(df)
    
    # 1. Summary Stats
    print("\n--- Summary Statistics ---")
    stats = eda.generate_summary_stats()
    print(f"Total Rows: {stats['general']['total_rows']}")
    print(f"Missing Values: {stats['general']['missing_values_count']}")
    
    # 2. Automated Insights
    print("\n--- Automated Insights ---")
    insights = eda.generate_insights(date_col='Date', numeric_targets=['Daily_Sales'], cat_targets=['Product_Category'])
    for insight in insights:
        print(f"- {insight}")
        
    # 3. Pattern Detection
    print("\n--- Pattern Detection (Daily_Sales) ---")
    patterns = eda.detect_patterns('Daily_Sales')
    for p in patterns:
        print(f"! {p}")
        
    # 4. Generate HTML Report
    report_path = "eda_sample_report.html"
    print(f"\n--- Generating Full Report: {report_path} ---")
    eda.generate_eda_report(report_path)
    print("Done! Open the HTML file in your browser to view the interactive plots.")

if __name__ == "__main__":
    main()
