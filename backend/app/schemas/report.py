from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Dict, Any

class FinancialReportOut(BaseModel):
    id: UUID
    statement_id: UUID
    health_score: int
    spending_summary: Dict[str, float]
    budget_recommendations: Dict[str, Any]
    investment_readiness: Dict[str, Any]
    risk_alert: Dict[str, Any] = {}

    full_report_markdown: str
    created_at: datetime

    class Config:
        from_attributes = True
