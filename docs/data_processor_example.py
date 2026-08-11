import os
import pandas as pd
import sys

# Add backend to path to import DataProcessor
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.data_processor import DataProcessor

def main():
    # 1. Create some messy sample data
    data = {
        'CustomerID': [1, 2, 2, 4, 5, 6],
        ' First Name ': [' John ', 'Jane', 'Jane', 'Alice', 'Bob', None],
        'Purchase Amount': [100.50, 200.0, 200.0, np.nan, 9999.99, 150.0],
        'Purchase Date': ['2023-10-01', '2023-10-02', '2023-10-02', '2023-10-03', '2023-10-04', '2023-10-05'],
        'Category': ['Electronics', 'Books', 'Books', 'Clothing', 'Electronics', 'Electronics']
    }
    
    # Save to a temporary CSV
    import numpy as np
    pd.DataFrame(data).to_csv('messy_data.csv', index=False)
    
    # 2. Initialize DataProcessor
    print("Initializing DataProcessor...")
    processor = DataProcessor()
    
    # 3. Load Data
    print("\n--- Loading Data ---")
    processor.load_csv('messy_data.csv')
    print(f"Loaded {len(processor.get_dataframe())} rows.")
    
    # 4. Data Quality Assessment (Before)
    print("\n--- Quality Assessment (Before) ---")
    report = processor.generate_quality_report()
    print(f"Overall Quality Score: {report['overall_quality_score']}")
    print(f"Duplicates: {report['duplicate_rows']}")
    
    # 5. Data Cleaning Pipeline
    print("\n--- Running Cleaning Pipeline ---")
    processor.remove_duplicates()
    processor.standardize_column_names()
    processor.trim_strings()
    processor.handle_missing_values(strategy='mean', columns=['purchase_amount'])
    processor.handle_missing_values(strategy='mode', columns=['first_name'])
    processor.remove_outliers(method='zscore', threshold=2.0, columns=['purchase_amount'])
    
    # 6. Feature Engineering
    print("\n--- Feature Engineering ---")
    processor.create_date_features('purchase_date')
    processor.encode_categorical(method='onehot', columns=['category'])
    
    # 7. Quality Assessment (After)
    print("\n--- Quality Assessment (After) ---")
    report = processor.generate_quality_report()
    print(f"Overall Quality Score: {report['overall_quality_score']}")
    print(f"Duplicates: {report['duplicate_rows']}")
    
    # 8. View Cleaning Log
    print("\n--- Cleaning Log ---")
    summary = processor.generate_cleaning_summary()
    print(f"Operations Performed: {summary['operations']}")
    
    # 9. Clean up
    os.remove('messy_data.csv')
    print("\nDone! Cleaned DataFrame:")
    print(processor.get_dataframe().head())

if __name__ == "__main__":
    main()
