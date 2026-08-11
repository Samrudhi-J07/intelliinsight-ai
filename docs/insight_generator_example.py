"""
Example Usage script for the AI Insight Generator module.
"""
import os
import sys
import pandas as pd
import numpy as np

# Adjust imports to access the backend folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.insight_generator import InsightGenerator
from app.services.data_processor import DataProcessor

def main():
    print("🚀 Initializing AI Insight Generator Demo...\n")
    
    # 1. Generate realistic mock data
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
    data = pd.DataFrame({
        'date': dates,
        'product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'], len(dates)),
        'category': np.random.choice(['Electronics', 'Accessories', 'Gaming'], len(dates)),
        'sales': np.random.normal(5000, 1500, len(dates)),
        'quantity': np.random.poisson(50, len(dates)),
        'region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
        'customer': np.random.choice(['Business', 'Consumer', 'Enterprise'], len(dates))
    })
    
    # Inject business trends and anomalies
    data['sales'] = data['sales'] + np.linspace(0, 3000, len(dates))  # Upward trend
    data.loc[100, 'sales'] = 18000 # Spike
    data.loc[250, 'sales'] = 100   # Drop
    
    # Clean data (optional, but good practice)
    processor = DataProcessor()
    processor.df = data
    processor.standardize_column_names()
    clean_df = processor.get_dataframe()
    
    # 2. Instantiate the generator
    generator = InsightGenerator(clean_df)
    
    # 3. Generate insights and recommendations
    generator.generate_all_insights()
    generator.get_recommendations()
    
    # 4. Output the full text report
    report = generator.generate_report(format='text')
    print(report)
    
    # 5. Output JSON format to a file
    json_report = generator.generate_report(format='json')
    with open('insight_report.json', 'w') as f:
        f.write(json_report)
        
    print("\n✅ Saved detailed JSON report to 'insight_report.json'")

if __name__ == "__main__":
    main()
