import os
import pytest
import pandas as pd
import numpy as np
from backend.app.services.data_processor import DataProcessor

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        'ID': [1, 2, 2, 4, 5],
        'Name ': [' Alice ', 'Bob', 'Bob', 'David', 'Eve'],
        'Age': [25, 30, 30, np.nan, 200], # Contains duplicate, missing, and outlier
        'Date': ['2023-01-01', '2023-01-02', '2023-01-02', '2023-01-04', '2023-01-05'],
        'Score': [85.5, 90.0, 90.0, 78.2, np.nan]
    })

@pytest.fixture
def processor(sample_data):
    dp = DataProcessor()
    dp.df = sample_data
    return dp

def test_remove_duplicates(processor):
    df = processor.remove_duplicates()
    assert len(df) == 4 # One duplicate removed

def test_handle_missing_values(processor):
    df = processor.handle_missing_values(strategy='mean', columns=['Age'])
    assert not df['Age'].isna().any()
    
def test_standardize_column_names(processor):
    df = processor.standardize_column_names()
    assert 'name_' in df.columns or 'name' in df.columns
    assert 'ID' not in df.columns
    assert 'id' in df.columns
    
def test_trim_strings(processor):
    df = processor.trim_strings()
    assert df['Name '].iloc[0] == 'Alice'
    
def test_remove_outliers(processor):
    # Using zscore to catch the 200 age
    df = processor.remove_outliers(method='zscore', threshold=1.5, columns=['Age'])
    assert len(df) < 5
    assert 200 not in df['Age'].values
    
def test_quality_report(processor):
    report = processor.generate_quality_report()
    assert report['total_rows'] == 5
    assert report['duplicate_rows'] == 1
    assert 'Age' in report['missing_values']
    
def test_create_date_features(processor):
    df = processor.create_date_features('Date')
    assert 'Date_year' in df.columns
    assert 'Date_month' in df.columns
    assert df['Date_year'].iloc[0] == 2023
    
def test_validation(processor):
    assert processor.validate_schema(['ID', 'Name ', 'Age']) == True
    assert processor.validate_schema(['MissingCol']) == False
    assert processor.validate_range('Score', 0, 100) == False # because NaN fails <100 unless filled, wait, nan is False for < and > so it returns False. Actually our validation checks for out_of_range.

def test_log_operations(processor):
    processor.remove_duplicates()
    processor.trim_strings()
    log = processor.get_cleaning_log()
    assert len(log) == 2
    assert log[0]['operation'] == 'remove_duplicates'
