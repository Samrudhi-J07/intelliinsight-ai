import asyncio
import pandas as pd
import numpy as np
import datetime
import uuid

# Global state for active alerts
active_alerts = []

class AmbientMonitor:
    def __init__(self):
        self.is_running = False
        self.last_scanned_hashes = {}
        
    async def start(self):
        self.is_running = True
        print("Ambient Intelligence Monitoring Started.")
        while self.is_running:
            try:
                self.scan_datasets()
            except Exception as e:
                print(f"Error in ambient monitor: {e}")
            await asyncio.sleep(10) # 10 second polling
            
    def stop(self):
        self.is_running = False
        
    def scan_datasets(self):
        from app.main import get_loaded_datasets
        dfs = get_loaded_datasets()
        
        for dataset_name, df in dfs.items():
            # Basic hashing to prevent re-scanning unchanged data (for prototype simplicity, check len)
            current_hash = f"{len(df)}_{len(df.columns)}"
            if self.last_scanned_hashes.get(dataset_name) == current_hash:
                continue
                
            self.last_scanned_hashes[dataset_name] = current_hash
            
            # Run simple anomaly detection
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                # Need at least some data
                if len(df[col].dropna()) < 10:
                    continue
                    
                col_data = df[col].dropna()
                mean = col_data.mean()
                std = col_data.std()
                
                # Check the most recent 5% of data or last 5 rows
                recent_idx = max(1, int(len(col_data) * 0.05))
                recent_data = col_data.iloc[-recent_idx:]
                
                if std > 0:
                    recent_mean = recent_data.mean()
                    z_score = (recent_mean - mean) / std
                    
                    if abs(z_score) > 2.5: # 2.5 standard deviations anomaly threshold
                        trend = "drop" if z_score < 0 else "spike"
                        self.create_alert(
                            dataset=dataset_name,
                            title=f"Significant {trend} detected in {col}",
                            description=f"The recent average of {col} deviated by {abs(z_score):.1f} standard deviations from the historical mean.",
                            severity="high" if abs(z_score) > 3.5 else "medium"
                        )
                        break # Only trigger one alert per dataset scan to avoid spam
                        
    def create_alert(self, dataset: str, title: str, description: str, severity: str):
        alert = {
            "id": str(uuid.uuid4()),
            "dataset": dataset,
            "title": title,
            "description": description,
            "severity": severity,
            "timestamp": datetime.datetime.now().isoformat()
        }
        # Insert at the beginning
        active_alerts.insert(0, alert)
        
        # Keep only the top 50 alerts
        if len(active_alerts) > 50:
            active_alerts.pop()
            
        # Send Email Notification if enabled
        try:
            from app.api.endpoints.settings import load_settings
            from app.services.email_service import email_service
            
            settings = load_settings()
            if settings.get("email_alerts"):
                email_body = f"An anomaly was detected by the Ambient Monitor.\n\nDataset: {dataset}\nSeverity: {severity.upper()}\n\nDetails:\n{description}"
                email_service.send_email(
                    to_email=settings.get("email", "admin@enterprise.com"),
                    subject=f"[{severity.upper()}] Anomaly Alert: {title}",
                    body=email_body
                )
        except Exception as e:
            print(f"Failed to send anomaly email: {e}")
