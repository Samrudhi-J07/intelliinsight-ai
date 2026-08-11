from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
import pandas as pd

from app.db.database import get_db
from app.db.models import Dataset
from ml.report_generator import ReportGenerator

router = APIRouter()

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../data/reports'))

@router.post("/api/reports/generate")
async def generate_report(
    dataset: str = None, 
    format: str = 'pdf'
):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if dataset and dataset in dfs:
        df = dfs[dataset]
        dataset_name = dataset
    else:
        if not dfs:
            raise HTTPException(status_code=404, detail="No datasets available")
        dataset_name = list(dfs.keys())[0]
        df = dfs[dataset_name]
        
    try:
            
        generator = ReportGenerator(output_dir=REPORTS_DIR)
        
        if format.lower() == 'pdf':
            filepath = generator.generate_pdf_report(df, report_name=dataset_name)
            media_type = 'application/pdf'
        elif format.lower() == 'excel':
            filepath = generator.generate_excel_report(df, report_name=dataset_name)
            media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        else:
            raise HTTPException(status_code=400, detail="Invalid format. Use 'pdf' or 'excel'.")
            
        # Return the generated file as a downloadable response
        return FileResponse(path=filepath, filename=os.path.basename(filepath), media_type=media_type)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

class ScheduleReportRequest(BaseModel):
    dataset: str
    frequency: str
    email: str

@router.post("/api/reports/schedule")
async def schedule_report(req: ScheduleReportRequest):
    from app.main import get_loaded_datasets
    from app.services.email_service import EmailService
    
    dfs = get_loaded_datasets()
    if req.dataset not in dfs:
        raise HTTPException(status_code=404, detail="Dataset not found")
        
    df = dfs[req.dataset]
    
    try:
        # 1. Generate the report to attach
        generator = ReportGenerator(output_dir=REPORTS_DIR)
        filepath = generator.generate_pdf_report(df, report_name=req.dataset)
        
        # 2. Setup Email
        email_svc = EmailService()
        subject = f"Scheduled Report: {req.dataset} ({req.frequency.capitalize()})"
        body = f"""
        <html>
            <body>
                <h2>IntelliInsight Automated Reporting</h2>
                <p>Hello,</p>
                <p>You have been subscribed to receive <b>{req.frequency}</b> reports for the dataset <b>{req.dataset}</b>.</p>
                <p>Your first report is attached to this email.</p>
                <br/>
                <p>Best regards,<br/>IntelliInsight AI Platform</p>
            </body>
        </html>
        """
        
        # 3. Send Email
        email_svc.send_report_email(
            recipient_email=req.email,
            subject=subject,
            html_body=body,
            attachment_filepath=filepath
        )
        
        return {"status": "success", "message": f"Successfully scheduled! Initial email sent to {req.email}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to schedule and send email: {str(e)}")

class MultiAgentReportRequest(BaseModel):
    query: str
    dataset: str = None

@router.post("/api/reports/multi-agent")
async def generate_multi_agent_report(req: MultiAgentReportRequest):
    from app.main import get_loaded_datasets
    from app.services.agents.orchestrator import MultiAgentOrchestrator
    
    dfs = get_loaded_datasets()
    if not dfs:
        raise HTTPException(status_code=404, detail="No datasets available")
        
    # If a specific dataset is not provided, use all of them or the first one
    # The orchestrator handles multiple datasets in its schema
    try:
        orchestrator = MultiAgentOrchestrator(dfs)
        # Force the planner to generate a report
        enforced_query = f"{req.query}. Make sure to generate a formal business report."
        result = orchestrator.process_query(enforced_query)
        
        return {
            "status": result.get("status", "error"),
            "report_markdown": result.get("report_markdown"),
            "chart_json": result.get("chart_json"),
            "agent_thoughts": result.get("agent_thoughts")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Multi-Agent Report generation failed: {str(e)}")
