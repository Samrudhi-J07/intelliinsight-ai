import pandas as pd
import numpy as np
import re
import hashlib

class ComplianceEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        
        # Simple regex patterns for common PII
        self.patterns = {
            'Email': r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$',
            'SSN': r'^\d{3}-\d{2}-\d{4}$',
            'Phone': r'^\+?1?\s*\(?-*\.*(\d{3})\)?\.*-*\s*(\d{3})\.*-*\s*(\d{4})$',
            'Credit Card': r'(?:\d{4}[ -]?){3}\d{4}',
            'IP Address': r'^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$'
        }
        
        # Column name heuristics (case-insensitive)
        self.column_heuristics = {
            'Name': ['name', 'first_name', 'last_name', 'full_name'],
            'Address': ['address', 'street', 'city', 'state', 'zip', 'postal'],
            'Financial': ['salary', 'income', 'balance', 'account_number', 'routing'],
            'Health (PHI)': ['diagnosis', 'medical', 'patient', 'treatment', 'blood_type', 'dob']
        }

    def scan_for_pii(self):
        """Scans the dataframe and returns a list of flagged columns with their risk type and level."""
        flagged_columns = []
        overall_risk_score = 0
        total_columns = len(self.df.columns)
        
        # We sample up to 100 rows to speed up regex scanning
        sample_df = self.df.sample(min(100, len(self.df))) if len(self.df) > 0 else self.df
        
        for col in self.df.columns:
            col_lower = col.lower()
            detected_types = set()
            risk_level = "Low"
            
            # 1. Check heuristics based on column names
            for pii_type, keywords in self.column_heuristics.items():
                if any(keyword in col_lower for keyword in keywords):
                    detected_types.add(pii_type)
                    if pii_type in ['Financial', 'Health (PHI)']:
                        risk_level = "Critical"
                        overall_risk_score += 3
                    else:
                        risk_level = "High" if risk_level != "Critical" else "Critical"
                        overall_risk_score += 2
                        
            # 2. Check regex patterns on data
            if risk_level != "Critical" and len(sample_df) > 0:
                # only check object/string columns for regex
                if self.df[col].dtype == 'object':
                    for pii_type, pattern in self.patterns.items():
                        # count matches
                        matches = sample_df[col].astype(str).str.contains(pattern, regex=True, na=False)
                        if matches.sum() > 0:
                            detected_types.add(pii_type)
                            if pii_type in ['SSN', 'Credit Card']:
                                risk_level = "Critical"
                                overall_risk_score += 3
                            else:
                                risk_level = "High" if risk_level != "Critical" else "Critical"
                                overall_risk_score += 2
            
            if detected_types:
                flagged_columns.append({
                    "column": col,
                    "types": list(detected_types),
                    "risk_level": risk_level
                })
                
        # Calculate a 0-100 compliance score (100 = perfectly clean)
        # Assuming each flagged column reduces the score
        max_possible_risk = total_columns * 3
        if max_possible_risk > 0:
            compliance_score = max(0, 100 - int((overall_risk_score / max_possible_risk) * 100))
        else:
            compliance_score = 100
            
        return {
            "compliance_score": compliance_score,
            "flagged_columns": flagged_columns
        }

    def anonymize(self, columns: list, strategy: str):
        """
        Anonymizes the specified columns in the dataframe IN PLACE based on the strategy.
        Strategies: 'mask', 'hash', 'drop'
        """
        for col in columns:
            if col not in self.df.columns:
                continue
                
            if strategy == 'drop':
                self.df.drop(columns=[col], inplace=True)
            elif strategy == 'mask':
                # Replace everything except the last 4 characters with * (if string)
                if self.df[col].dtype == 'object':
                    self.df[col] = self.df[col].astype(str).apply(
                        lambda x: '*' * max(0, len(x)-4) + x[-4:] if len(x) > 4 else '*' * len(x)
                    )
                else:
                    # For numeric, just mask completely with 0 or NaN, or convert to string and mask
                    self.df[col] = 0
            elif strategy == 'hash':
                self.df[col] = self.df[col].astype(str).apply(
                    lambda x: hashlib.sha256(x.encode()).hexdigest() if pd.notnull(x) else x
                )
        return True
