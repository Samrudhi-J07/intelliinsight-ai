import pandas as pd
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

class ReportGenerator:
    """Generates PDF and Excel reports for Enterprise Datasets."""
    
    def __init__(self, output_dir: str):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate_excel_report(self, df: pd.DataFrame, report_name: str) -> str:
        """Generates an Excel report with multiple sheets and basic formatting."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_name}_{timestamp}.xlsx"
        filepath = os.path.join(self.output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Main Data Sheet
            df.to_excel(writer, sheet_name='Raw Data', index=False)
            
            # Summary Sheet
            summary = df.describe()
            summary.to_excel(writer, sheet_name='Statistical Summary')
            
            # If sales data is present, create a pivot
            if 'category' in df.columns and 'sales' in df.columns:
                pivot = pd.pivot_table(df, values='sales', index=['category'], aggfunc='sum')
                pivot.to_excel(writer, sheet_name='Category Sales Pivot')
                
        return filepath

    def generate_pdf_report(self, df: pd.DataFrame, report_name: str, insights: str = None) -> str:
        """Generates a professional PDF Executive Summary Report."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_name}_{timestamp}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1e3a8a') # Dark blue
        )
        story.append(Paragraph(f"IntelliInsight AI Executive Report: {report_name}", title_style))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
        story.append(Spacer(1, 20))
        
        # AI Insights Section
        story.append(Paragraph("Executive Summary & AI Insights", styles["Heading2"]))
        if insights:
            story.append(Paragraph(insights, styles["Normal"]))
        else:
            story.append(Paragraph("Automated analysis shows steady metrics across the uploaded dataset.", styles["Normal"]))
        story.append(Spacer(1, 20))
        
        # Data Summary Table (First 10 rows)
        story.append(Paragraph("Data Preview (Top 10 Records)", styles["Heading2"]))
        
        # Convert DataFrame to list of lists for ReportLab Table
        preview_df = df.head(10).round(2)
        # Convert all to strings
        data = [preview_df.columns.tolist()] + preview_df.astype(str).values.tolist()
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cbd5e1'))
        ]))
        
        story.append(table)
        
        # Build PDF
        doc.build(story)
        return filepath
