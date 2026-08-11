from fastapi import APIRouter
from app.utils.token_counter import token_counter

router = APIRouter()

@router.get("/api/usage")
def get_usage_metrics():
    """Returns real-time token usage metrics for the dashboard"""
    return token_counter.get_usage_report()
