import os
import sys
import streamlit as st
import pandas as pd
import numpy as np

# Add root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.app.services.data_processor import DataProcessor

# --- Page Config ---
st.set_page_config(
    page_title="IntelliInsight AI",
    page_icon="📊",
    layout="wide"
)

# --- Data Generation Helper (Mock) ---
@st.cache_data
def load_mock_data() -> pd.DataFrame:
    """Generate and clean mock data for the UI."""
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
    
    processor = DataProcessor()
    processor.df = data
    processor.standardize_column_names()
    processor.remove_duplicates()
    processor.correct_data_types()
    
    return processor.get_dataframe()

def init_session_state():
    if "df" not in st.session_state:
        with st.spinner("Loading sample dataset..."):
            st.session_state.df = load_mock_data()

init_session_state()

# --- Sidebar Navigation ---
st.sidebar.title("📊 IntelliInsight AI")
st.sidebar.divider()

page = st.sidebar.radio(
    "Go to",
    ["Home", "Upload", "Analytics", "Chat", "Reports", "Predictions"]
)

# --- Routing ---
if page == "Home":
    st.title("Welcome to IntelliInsight AI")
    st.write("Your intelligent data assistant.")
    
elif page == "Upload":
    st.title("Data Upload")
    st.write("Upload module coming soon...")
    
elif page == "Analytics":
    st.title("Analytics Dashboard")
    st.write("Analytics module coming soon...")
    
elif page == "Chat":
    import sys
    sys.path.append(os.path.dirname(__file__))
    from pages.chat import chat_page
    chat_page()
    
elif page == "Reports":
    st.title("Generated Reports")
    st.write("Reports module coming soon...")
    
elif page == "Predictions":
    st.title("AI Predictions")
    st.write("Predictions module coming soon...")