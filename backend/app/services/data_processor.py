import os
import logging
from typing import List, Dict, Any, Optional, Union
import pandas as pd
import numpy as np
from scipy import stats
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine

logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Comprehensive Data Cleaning and Processing Module for IntelliInsight AI.
    Handles loading, cleaning, feature engineering, validation, and quality assessment.
    """
    
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.cleaning_log: List[Dict[str, Any]] = []
        
    def _log_operation(self, operation: str, details: Dict[str, Any]):
        """Internal method to log operations for the cleaning summary."""
        log_entry = {"operation": operation, "details": details}
        self.cleaning_log.append(log_entry)
        logger.info(f"DataProcessor Operation: {operation} - {details}")

    # ==========================================
    # 1. Data Loading
    # ==========================================
    
    def detect_file_type(self, file_path: str) -> str:
        """Auto-detect file format based on extension."""
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        if ext == '.csv':
            return 'csv'
        elif ext in ['.xls', '.xlsx']:
            return 'excel'
        elif ext == '.json':
            return 'json'
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

    def load_csv(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load data from a CSV file."""
        try:
            self.df = pd.read_csv(file_path, **kwargs)
            self._log_operation("load_csv", {"file_path": file_path, "rows": len(self.df), "columns": len(self.df.columns)})
            return self.df
        except Exception as e:
            logger.error(f"Error loading CSV {file_path}: {e}")
            raise

    def load_excel(self, file_path: str, **kwargs) -> pd.DataFrame:
        """Load data from an Excel file."""
        try:
            self.df = pd.read_excel(file_path, **kwargs)
            self._log_operation("load_excel", {"file_path": file_path, "rows": len(self.df), "columns": len(self.df.columns)})
            return self.df
        except Exception as e:
            logger.error(f"Error loading Excel {file_path}: {e}")
            raise
            
    def load_from_database(self, connection_string: str, table_name: str, **kwargs) -> pd.DataFrame:
        """Load data from a SQL database."""
        try:
            engine = create_engine(connection_string)
            query = f"SELECT * FROM {table_name}"
            self.df = pd.read_sql(query, engine, **kwargs)
            self._log_operation("load_from_database", {"table_name": table_name, "rows": len(self.df), "columns": len(self.df.columns)})
            return self.df
        except Exception as e:
            logger.error(f"Error loading from database {table_name}: {e}")
            raise

    # ==========================================
    # 2. Data Cleaning
    # ==========================================

    def remove_duplicates(self) -> pd.DataFrame:
        """Remove duplicate rows from the DataFrame."""
        if self.df is None:
            raise ValueError("No data loaded.")
        initial_rows = len(self.df)
        self.df.drop_duplicates(inplace=True)
        dropped_rows = initial_rows - len(self.df)
        self._log_operation("remove_duplicates", {"dropped_rows": dropped_rows})
        return self.df

    def handle_missing_values(self, strategy: str = 'mean', columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Handle null values using various strategies.
        Strategies: 'mean', 'median', 'mode', 'drop', 'ffill', 'bfill'
        """
        if self.df is None:
            raise ValueError("No data loaded.")
            
        cols = columns if columns else self.df.columns
        
        for col in cols:
            if strategy == 'mean' and pd.api.types.is_numeric_dtype(self.df[col]):
                self.df[col].fillna(self.df[col].mean(), inplace=True)
            elif strategy == 'median' and pd.api.types.is_numeric_dtype(self.df[col]):
                self.df[col].fillna(self.df[col].median(), inplace=True)
            elif strategy == 'mode':
                self.df[col].fillna(self.df[col].mode()[0], inplace=True)
            elif strategy == 'ffill':
                self.df[col].fillna(method='ffill', inplace=True)
            elif strategy == 'bfill':
                self.df[col].fillna(method='bfill', inplace=True)
        
        if strategy == 'drop':
            if columns:
                self.df.dropna(subset=columns, inplace=True)
            else:
                self.df.dropna(inplace=True)
                
        self._log_operation("handle_missing_values", {"strategy": strategy, "columns_affected": cols})
        return self.df

    def correct_data_types(self) -> pd.DataFrame:
        """Auto-detect and fix data types."""
        if self.df is None:
            raise ValueError("No data loaded.")
        
        # Convert object columns to datetime if they look like dates
        for col in self.df.select_dtypes(include=['object']).columns:
            try:
                # Basic check to avoid converting random strings to dates
                if self.df[col].str.contains(r'^\d{4}-\d{2}-\d{2}', na=False).any():
                    self.df[col] = pd.to_datetime(self.df[col])
            except (ValueError, TypeError):
                pass
                
        # Attempt to convert to numeric where possible
        for col in self.df.select_dtypes(include=['object']).columns:
            try:
                self.df[col] = pd.to_numeric(self.df[col])
            except (ValueError, TypeError):
                pass
                
        self._log_operation("correct_data_types", {"dtypes": self.df.dtypes.apply(str).to_dict()})
        return self.df

    def remove_outliers(self, method: str = 'iqr', threshold: float = 1.5, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Remove outliers from numerical columns."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        cols = columns if columns else self.df.select_dtypes(include=[np.number]).columns
        initial_rows = len(self.df)
        
        if method == 'iqr':
            for col in cols:
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                self.df = self.df[(self.df[col] >= lower_bound) & (self.df[col] <= upper_bound) | (self.df[col].isna())]
        elif method == 'zscore':
            for col in cols:
                # Fill na temporally to calculate zscore, but keep rows with na intact
                z_scores = np.abs(stats.zscore(self.df[col].fillna(self.df[col].mean())))
                self.df = self.df[(z_scores < threshold) | (self.df[col].isna())]
                
        dropped_rows = initial_rows - len(self.df)
        self._log_operation("remove_outliers", {"method": method, "threshold": threshold, "dropped_rows": dropped_rows})
        return self.df

    def standardize_column_names(self) -> pd.DataFrame:
        """Convert column names to snake_case and remove spaces/special characters."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        import re
        old_cols = list(self.df.columns)
        new_cols = []
        for col in old_cols:
            # Replace spaces with underscores, lower case, remove special chars
            clean = re.sub(r'[^a-zA-Z0-9_]', '', col.replace(' ', '_').lower())
            new_cols.append(clean)
            
        self.df.columns = new_cols
        self._log_operation("standardize_column_names", {"old": old_cols, "new": new_cols})
        return self.df
        
    def trim_strings(self) -> pd.DataFrame:
        """Remove leading/trailing whitespace from string columns."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        str_cols = self.df.select_dtypes(include=['object']).columns
        for col in str_cols:
            # only apply to strings
            if self.df[col].map(type).eq(str).any():
                self.df[col] = self.df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
                
        self._log_operation("trim_strings", {"columns": list(str_cols)})
        return self.df

    def normalize_text_columns(self) -> pd.DataFrame:
        """Convert text columns to lowercase."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        str_cols = self.df.select_dtypes(include=['object']).columns
        for col in str_cols:
            if self.df[col].map(type).eq(str).any():
                self.df[col] = self.df[col].apply(lambda x: x.lower() if isinstance(x, str) else x)
                
        self._log_operation("normalize_text_columns", {"columns": list(str_cols)})
        return self.df

    # ==========================================
    # 3. Data Quality Assessment
    # ==========================================

    def generate_quality_report(self) -> Dict[str, Any]:
        """Generate a comprehensive data quality report."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        total_rows = len(self.df)
        report = {
            "total_rows": total_rows,
            "total_columns": len(self.df.columns),
            "duplicate_rows": self.df.duplicated().sum(),
            "missing_values": self.df.isna().sum().to_dict(),
            "missing_percentage": (self.df.isna().sum() / total_rows * 100).to_dict(),
            "data_types": self.df.dtypes.apply(str).to_dict(),
            "unique_counts": self.df.nunique().to_dict()
        }
        
        # Numeric stats
        num_df = self.df.select_dtypes(include=[np.number])
        if not num_df.empty:
            report["numeric_summary"] = num_df.describe().to_dict()
            report["correlation_matrix"] = num_df.corr().to_dict()
            
        # Overall quality score (heuristic)
        missing_penalty = min(100, (sum(report["missing_percentage"].values()) / len(report["missing_percentage"])) * 2)
        duplicate_penalty = min(100, (report["duplicate_rows"] / total_rows) * 100)
        report["overall_quality_score"] = round(100 - (missing_penalty * 0.7) - (duplicate_penalty * 0.3), 2)
        
        return report

    def visualize_quality_report(self):
        """Generate Plotly figures for data quality."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        report = self.generate_quality_report()
        
        # Missing values bar chart
        missing_df = pd.DataFrame({
            'Column': list(report["missing_percentage"].keys()),
            'Missing %': list(report["missing_percentage"].values())
        })
        fig_missing = px.bar(missing_df, x='Column', y='Missing %', title='Missing Values per Column')
        
        # Correlation heatmap
        fig_corr = None
        if "correlation_matrix" in report:
            corr_df = pd.DataFrame(report["correlation_matrix"])
            fig_corr = px.imshow(corr_df, title='Correlation Matrix')
            
        return {"missing_values_plot": fig_missing, "correlation_plot": fig_corr}

    # ==========================================
    # 4. Feature Engineering
    # ==========================================

    def create_date_features(self, date_column: str) -> pd.DataFrame:
        """Extract date parts into new columns."""
        if self.df is None:
            raise ValueError("No data loaded.")
        
        if not pd.api.types.is_datetime64_any_dtype(self.df[date_column]):
            self.df[date_column] = pd.to_datetime(self.df[date_column])
            
        self.df[f"{date_column}_year"] = self.df[date_column].dt.year
        self.df[f"{date_column}_month"] = self.df[date_column].dt.month
        self.df[f"{date_column}_day"] = self.df[date_column].dt.day
        self.df[f"{date_column}_dayofweek"] = self.df[date_column].dt.dayofweek
        self.df[f"{date_column}_quarter"] = self.df[date_column].dt.quarter
        
        self._log_operation("create_date_features", {"column": date_column})
        return self.df

    def create_lag_features(self, target_column: str, lags: List[int] = [1, 7, 30]) -> pd.DataFrame:
        """Create lagged values for time series."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        for lag in lags:
            self.df[f"{target_column}_lag_{lag}"] = self.df[target_column].shift(lag)
            
        self._log_operation("create_lag_features", {"column": target_column, "lags": lags})
        return self.df

    def create_rolling_features(self, target_column: str, windows: List[int] = [7, 30, 90]) -> pd.DataFrame:
        """Create rolling mean/std statistics."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        for window in windows:
            self.df[f"{target_column}_rolling_mean_{window}"] = self.df[target_column].rolling(window=window).mean()
            self.df[f"{target_column}_rolling_std_{window}"] = self.df[target_column].rolling(window=window).std()
            
        self._log_operation("create_rolling_features", {"column": target_column, "windows": windows})
        return self.df

    def encode_categorical(self, method: str = 'onehot', columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Encode categorical variables."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        cols = columns if columns else self.df.select_dtypes(include=['object', 'category']).columns
        
        if method == 'onehot':
            self.df = pd.get_dummies(self.df, columns=cols, drop_first=True)
        elif method == 'label':
            from sklearn.preprocessing import LabelEncoder
            le = LabelEncoder()
            for col in cols:
                self.df[col] = le.fit_transform(self.df[col].astype(str))
                
        self._log_operation("encode_categorical", {"method": method, "columns": list(cols)})
        return self.df

    def scale_features(self, method: str = 'standard', columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Scale numerical features."""
        if self.df is None:
            raise ValueError("No data loaded.")
            
        cols = columns if columns else self.df.select_dtypes(include=[np.number]).columns
        
        if method == 'standard':
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
        elif method == 'minmax':
            from sklearn.preprocessing import MinMaxScaler
            scaler = MinMaxScaler()
        elif method == 'robust':
            from sklearn.preprocessing import RobustScaler
            scaler = RobustScaler()
        else:
            raise ValueError(f"Unknown scaling method: {method}")
            
        self.df[cols] = scaler.fit_transform(self.df[cols])
        self._log_operation("scale_features", {"method": method, "columns": list(cols)})
        return self.df

    # ==========================================
    # 5. Data Validation
    # ==========================================

    def validate_schema(self, expected_columns: List[str]) -> bool:
        """Validate DataFrame contains expected columns."""
        if self.df is None:
            return False
        missing = [col for col in expected_columns if col not in self.df.columns]
        if missing:
            logger.warning(f"Schema validation failed. Missing columns: {missing}")
            return False
        return True

    def check_data_types(self, expected_types: Dict[str, Any]) -> bool:
        """Validate data types of columns."""
        if self.df is None:
            return False
            
        for col, expected_type in expected_types.items():
            if col in self.df.columns:
                if not pd.api.types.is_dtype_equal(self.df[col].dtype, expected_type):
                    logger.warning(f"Type validation failed for {col}. Expected {expected_type}, got {self.df[col].dtype}")
                    return False
        return True

    def validate_range(self, column: str, min_val: float, max_val: float) -> bool:
        """Validate all values in a column are within range."""
        if self.df is None or column not in self.df.columns:
            return False
            
        out_of_range = self.df[(self.df[column] < min_val) | (self.df[column] > max_val)]
        if not out_of_range.empty:
            logger.warning(f"Range validation failed for {column}. {len(out_of_range)} values out of range.")
            return False
        return True

    def validate_uniqueness(self, columns: List[str]) -> bool:
        """Check for unique constraints across specified columns."""
        if self.df is None:
            return False
        
        is_unique = not self.df.duplicated(subset=columns).any()
        if not is_unique:
            logger.warning(f"Uniqueness validation failed for columns: {columns}")
        return is_unique

    # ==========================================
    # 6. Data Storage
    # ==========================================

    def save_cleaned_data(self, output_path: str) -> None:
        """Save cleaned data to a CSV file."""
        if self.df is None:
            raise ValueError("No data to save.")
        self.df.to_csv(output_path, index=False)
        self._log_operation("save_cleaned_data", {"output_path": output_path})

    def save_to_database(self, connection_string: str, table_name: str, if_exists: str = 'replace') -> None:
        """Save dataframe to database."""
        if self.df is None:
            raise ValueError("No data to save.")
        
        engine = create_engine(connection_string)
        self.df.to_sql(table_name, engine, if_exists=if_exists, index=False)
        self._log_operation("save_to_database", {"table_name": table_name, "if_exists": if_exists})

    def get_dataframe(self) -> pd.DataFrame:
        """Return the processed DataFrame."""
        if self.df is None:
            raise ValueError("No data loaded.")
        return self.df.copy()

    # ==========================================
    # 7. Reporting
    # ==========================================

    def generate_cleaning_summary(self) -> Dict[str, Any]:
        """Summary of cleaning operations performed."""
        return {
            "total_operations": len(self.cleaning_log),
            "operations": [entry["operation"] for entry in self.cleaning_log]
        }

    def get_cleaning_log(self) -> List[Dict[str, Any]]:
        """Detailed log of all operations."""
        return self.cleaning_log
