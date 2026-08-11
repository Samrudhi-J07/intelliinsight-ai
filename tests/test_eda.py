import os
import pytest
import pandas as pd
import numpy as np
from backend.app.services.eda import ExploratoryDataAnalysis

@pytest.fixture
def sample_data():
    dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
    np.random.seed(42)
    
    df = pd.DataFrame({
        'Date': dates,
        'Sales': np.random.normal(100, 15, 100) + np.linspace(0, 50, 100), # Trend + Noise
        'MarketingSpend': np.random.normal(50, 10, 100) + np.linspace(0, 25, 100), # Correlated with Sales
        'Category': np.random.choice(['Electronics', 'Books', 'Clothing'], 100, p=[0.5, 0.3, 0.2]),
        'Region': np.random.choice(['North', 'South'], 100)
    })
    
    # Introduce an outlier
    df.loc[50, 'Sales'] = 999 
    
    return df

@pytest.fixture
def eda(sample_data):
    return ExploratoryDataAnalysis(sample_data)

def test_summary_stats(eda):
    stats = eda.generate_summary_stats()
    assert 'general' in stats
    assert stats['general']['total_rows'] == 100
    assert 'numeric' in stats
    assert 'Sales' in stats['numeric']
    assert 'categorical' in stats
    assert 'Category' in stats['categorical']

def test_correlations(eda):
    corr = eda.analyze_correlations()
    assert 'pearson' in corr
    assert 'heatmap' in corr
    
    # Sales and MarketingSpend should be highly correlated due to the linear trend added to both
    sales_mkt_corr = corr['pearson']['Sales']['MarketingSpend']
    assert sales_mkt_corr > 0.5 

def test_categorical_analysis(eda):
    result = eda.analyze_categorical('Category', 'Region')
    assert 'crosstab' in result
    assert 'chi2_stat' in result
    assert 'p_value' in result

def test_pattern_detection(eda):
    patterns = eda.detect_patterns('Sales')
    # Should detect the 999 outlier
    assert len(patterns) > 0
    assert any("outliers > 3" in p for p in patterns)

def test_generate_insights(eda):
    insights = eda.generate_insights(date_col='Date', numeric_targets=['Sales'], cat_targets=['Category'])
    assert len(insights) > 0
    # Check for general format
    assert any("The dataset contains" in i for i in insights)
    # Check for categorical insight
    assert any("The most common category for Category is 'Electronics'" in i for i in insights)
