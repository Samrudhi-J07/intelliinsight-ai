import pandas as pd
import numpy as np
import scipy.stats as stats
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import statsmodels.api as sm
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class ExploratoryDataAnalysis:
    """
    Comprehensive Exploratory Data Analysis (EDA) module for IntelliInsight AI.
    """
    def __init__(self, df: pd.DataFrame):
        if not isinstance(df, pd.DataFrame):
            raise ValueError("Input must be a pandas DataFrame")
        self.df = df.copy()
        
    # ==========================================
    # 1. Statistical Analysis
    # ==========================================
    def generate_summary_stats(self) -> Dict[str, Any]:
        """Generate descriptive statistics."""
        summary = {}
        
        # Numeric Stats
        num_df = self.df.select_dtypes(include=[np.number])
        if not num_df.empty:
            num_stats = num_df.describe().T
            num_stats['median'] = num_df.median()
            num_stats['mode'] = num_df.mode().iloc[0]
            num_stats['skewness'] = num_df.skew()
            num_stats['kurtosis'] = num_df.kurtosis()
            summary['numeric'] = num_stats.to_dict(orient='index')
            
        # Categorical Stats
        cat_df = self.df.select_dtypes(include=['object', 'category'])
        if not cat_df.empty:
            cat_stats = cat_df.describe().T
            summary['categorical'] = cat_stats.to_dict(orient='index')
            
        # General Data info
        summary['general'] = {
            'total_rows': len(self.df),
            'total_columns': len(self.df.columns),
            'missing_values_count': self.df.isna().sum().to_dict(),
            'missing_values_percentage': (self.df.isna().mean() * 100).to_dict(),
            'unique_values_count': self.df.nunique().to_dict()
        }
        return summary

    # ==========================================
    # 2. Data Distribution Analysis
    # ==========================================
    def plot_distributions(self) -> Dict[str, go.Figure]:
        """Visualize distributions of all columns."""
        figures = {}
        
        num_cols = self.df.select_dtypes(include=[np.number]).columns
        cat_cols = self.df.select_dtypes(include=['object', 'category']).columns
        
        for col in num_cols:
            fig = make_subplots(rows=1, cols=3, subplot_titles=('Histogram & Density', 'Box Plot', 'Q-Q Plot'))
            
            # Histogram
            fig.add_trace(go.Histogram(x=self.df[col], name='Hist', nbinsx=30), row=1, col=1)
            # Box plot
            fig.add_trace(go.Box(y=self.df[col], name='Box'), row=1, col=2)
            
            # QQ Plot
            qq = stats.probplot(self.df[col].dropna(), dist="norm")
            fig.add_trace(go.Scatter(x=qq[0][0], y=qq[0][1], mode='markers', name='QQ'), row=1, col=3)
            # Add line to QQ plot
            fig.add_trace(go.Scatter(x=qq[0][0], y=qq[0][0]*qq[1][0] + qq[1][1], mode='lines', name='Fit'), row=1, col=3)
            
            fig.update_layout(title_text=f"Distribution Analysis for {col}")
            figures[f"{col}_dist"] = fig
            
        for col in cat_cols:
            val_counts = self.df[col].value_counts().reset_index()
            val_counts.columns = [col, 'count']
            # only plot top 20 categories if it's high cardinality
            if len(val_counts) > 20:
                val_counts = val_counts.head(20)
            fig = px.bar(val_counts, x=col, y='count', title=f"Frequency Distribution for {col} (Top 20)")
            figures[f"{col}_dist"] = fig
            
        return figures

    # ==========================================
    # 3. Correlation Analysis
    # ==========================================
    def analyze_correlations(self) -> Dict[str, Any]:
        """Correlation analysis."""
        num_df = self.df.select_dtypes(include=[np.number])
        if num_df.empty or len(num_df.columns) < 2:
            return {}
            
        pearson_corr = num_df.corr(method='pearson')
        spearman_corr = num_df.corr(method='spearman')
        
        # Heatmap figure
        heatmap = px.imshow(pearson_corr, title="Pearson Correlation Heatmap", text_auto=True)
        
        # Top correlated pairs
        corr_pairs = pearson_corr.unstack().reset_index()
        corr_pairs.columns = ['Feature 1', 'Feature 2', 'Correlation']
        corr_pairs = corr_pairs[corr_pairs['Feature 1'] != corr_pairs['Feature 2']]
        corr_pairs['Abs_Corr'] = corr_pairs['Correlation'].abs()
        corr_pairs = corr_pairs.sort_values(by='Abs_Corr', ascending=False).drop_duplicates(subset=['Correlation'])
        top_pairs = corr_pairs.head(10).to_dict(orient='records')
        
        return {
            "pearson": pearson_corr.to_dict(),
            "spearman": spearman_corr.to_dict(),
            "heatmap": heatmap,
            "top_correlated_pairs": top_pairs
        }

    # ==========================================
    # 4. Temporal Analysis
    # ==========================================
    def analyze_time_series(self, date_col: str, target_col: str) -> Dict[str, Any]:
        """Time series analysis including trend decomposition."""
        if date_col not in self.df.columns or target_col not in self.df.columns:
            raise ValueError(f"Columns {date_col} or {target_col} not found")
            
        df_ts = self.df[[date_col, target_col]].dropna().copy()
        if not pd.api.types.is_datetime64_any_dtype(df_ts[date_col]):
            df_ts[date_col] = pd.to_datetime(df_ts[date_col])
            
        df_ts = df_ts.set_index(date_col).sort_index()
        
        # Resample to daily if it has many data points to avoid noise
        if len(df_ts) > 100:
            df_ts = df_ts.resample('D').mean().ffill()
            
        result = {}
        
        # Trend Decomposition
        if len(df_ts) >= 14: # Need enough data for seasonal decomposition
            try:
                # Basic decomposition assuming period=7 (weekly)
                decomp = sm.tsa.seasonal_decompose(df_ts[target_col], period=7, extrapolate_trend='freq')
                
                fig = make_subplots(rows=4, cols=1, shared_xaxes=True, subplot_titles=('Observed', 'Trend', 'Seasonal', 'Residual'))
                fig.add_trace(go.Scatter(x=df_ts.index, y=decomp.observed, name="Observed"), row=1, col=1)
                fig.add_trace(go.Scatter(x=df_ts.index, y=decomp.trend, name="Trend"), row=2, col=1)
                fig.add_trace(go.Scatter(x=df_ts.index, y=decomp.seasonal, name="Seasonal"), row=3, col=1)
                fig.add_trace(go.Scatter(x=df_ts.index, y=decomp.resid, name="Residual", mode='markers'), row=4, col=1)
                fig.update_layout(title_text=f"Time Series Decomposition for {target_col}")
                result['decomposition_plot'] = fig
            except Exception as e:
                logger.warning(f"Could not perform seasonal decomposition: {e}")
                
        # Moving averages
        df_ts['MA_7'] = df_ts[target_col].rolling(window=7).mean()
        df_ts['MA_30'] = df_ts[target_col].rolling(window=30).mean()
        
        fig_ma = px.line(df_ts.reset_index(), x=date_col, y=[target_col, 'MA_7', 'MA_30'], title=f"Moving Averages for {target_col}")
        result['moving_averages_plot'] = fig_ma
        
        return result

    # ==========================================
    # 5. Categorical Analysis
    # ==========================================
    def analyze_categorical(self, col1: str, col2: str) -> Dict[str, Any]:
        """Cross-tabulations and Chi-square tests."""
        if col1 not in self.df.columns or col2 not in self.df.columns:
            raise ValueError(f"Columns not found")
            
        crosstab = pd.crosstab(self.df[col1], self.df[col2])
        chi2, p, dof, ex = stats.chi2_contingency(crosstab)
        
        fig = px.imshow(crosstab, text_auto=True, title=f"Cross-Tabulation: {col1} vs {col2}")
        
        return {
            "crosstab": crosstab.to_dict(),
            "chi2_stat": chi2,
            "p_value": p,
            "degrees_of_freedom": dof,
            "plot": fig
        }

    # ==========================================
    # 6. Pattern Detection
    # ==========================================
    def detect_patterns(self, target_col: str) -> List[str]:
        """Automated pattern detection on a specific numeric column."""
        if target_col not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[target_col]):
            return []
            
        patterns = []
        series = self.df[target_col].dropna()
        
        if series.empty:
            return []
            
        # Outlier spike detection
        z_scores = np.abs(stats.zscore(series))
        outliers_count = (z_scores > 3).sum()
        if outliers_count > 0:
            patterns.append(f"Detected {outliers_count} unusual spikes/drops (outliers > 3 std dev) in {target_col}.")
            
        # Skewness
        skew = series.skew()
        if skew > 1:
            patterns.append(f"{target_col} is highly right-skewed, indicating a long tail of high values.")
        elif skew < -1:
            patterns.append(f"{target_col} is highly left-skewed, indicating a long tail of low values.")
            
        # Missing data pattern
        missing_pct = self.df[target_col].isna().mean() * 100
        if missing_pct > 10:
            patterns.append(f"Data quality issue: {missing_pct:.1f}% of values in {target_col} are missing.")
            
        return patterns

    # ==========================================
    # 7. Automated Insights Generation
    # ==========================================
    def generate_insights(self, date_col: Optional[str] = None, numeric_targets: Optional[List[str]] = None, cat_targets: Optional[List[str]] = None) -> List[str]:
        """Generate natural language insights."""
        insights = []
        
        num_cols = self.df.select_dtypes(include=[np.number]).columns
        
        # General insights
        insights.append(f"The dataset contains {len(self.df)} rows and {len(self.df.columns)} columns.")
        
        # Correlation insights
        if len(num_cols) >= 2:
            corr_analysis = self.analyze_correlations()
            if 'top_correlated_pairs' in corr_analysis and corr_analysis['top_correlated_pairs']:
                top_pair = corr_analysis['top_correlated_pairs'][0]
                corr_val = top_pair['Correlation']
                f1, f2 = top_pair['Feature 1'], top_pair['Feature 2']
                strength = "strong" if abs(corr_val) > 0.7 else "moderate"
                direction = "positive" if corr_val > 0 else "negative"
                insights.append(f"A {strength} {direction} correlation ({corr_val:.2f}) was found between {f1} and {f2}.")
                
        # Temporal insights
        if date_col and numeric_targets:
            for target in numeric_targets:
                if target in num_cols:
                    df_ts = self.df[[date_col, target]].dropna().copy()
                    if not pd.api.types.is_datetime64_any_dtype(df_ts[date_col]):
                        df_ts[date_col] = pd.to_datetime(df_ts[date_col])
                    
                    # Year over year / Period over period basic heuristic
                    if len(df_ts) > 0:
                        start_val = df_ts[target].iloc[:len(df_ts)//10].mean() if len(df_ts)>10 else df_ts[target].iloc[0]
                        end_val = df_ts[target].iloc[-len(df_ts)//10:].mean() if len(df_ts)>10 else df_ts[target].iloc[-1]
                        
                        if start_val and start_val > 0:
                            pct_change = ((end_val - start_val) / start_val) * 100
                            direction = "increased" if pct_change > 0 else "decreased"
                            insights.append(f"Overall, {target} has {direction} by {abs(pct_change):.1f}% over the available time period.")
                            
        # Categorical insights
        if cat_targets:
            for cat in cat_targets:
                if cat in self.df.columns:
                    top_cat = self.df[cat].value_counts().idxmax()
                    pct = (self.df[cat].value_counts().max() / len(self.df[cat].dropna())) * 100
                    insights.append(f"The most common category for {cat} is '{top_cat}', representing {pct:.1f}% of the records.")

        return insights

    # ==========================================
    # 8. Report Generation
    # ==========================================
    def generate_eda_report(self, output_html_path: str):
        """Generate comprehensive EDA HTML report."""
        import plotly.io as pio
        
        html_content = ["<html><head><title>EDA Report</title></head><body>"]
        html_content.append("<h1>Exploratory Data Analysis Report</h1>")
        
        # 1. Executive Summary
        html_content.append("<h2>1. Executive Summary</h2>")
        insights = self.generate_insights()
        html_content.append("<ul>")
        for i in insights:
            html_content.append(f"<li>{i}</li>")
        html_content.append("</ul>")
        
        # 2. Correlations
        html_content.append("<h2>2. Correlation Analysis</h2>")
        corr = self.analyze_correlations()
        if 'heatmap' in corr:
            html_content.append(pio.to_html(corr['heatmap'], full_html=False))
            
        # 3. Distributions
        html_content.append("<h2>3. Distribution Analysis</h2>")
        dists = self.plot_distributions()
        # Just grab the first 5 to not overload the html
        for key, fig in list(dists.items())[:5]:
            html_content.append(pio.to_html(fig, full_html=False))
            
        html_content.append("</body></html>")
        
        with open(output_html_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(html_content))
            
        logger.info(f"EDA report successfully saved to {output_html_path}")
