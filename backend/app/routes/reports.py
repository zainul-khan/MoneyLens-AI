from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.report import FinancialReport
from app.models.statement import BankStatement
from app.schemas.report import FinancialReportOut
from app.routes.auth import get_current_user

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/statement/{statement_id}", response_model=FinancialReportOut)
def get_report_by_statement(
    statement_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify statement ownership
    statement = db.query(BankStatement).filter(
        BankStatement.id == statement_id,
        BankStatement.user_id == current_user.id
    ).first()
    
    if not statement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Statement not found"
        )
        
    report = db.query(FinancialReport).filter(
        FinancialReport.statement_id == statement_id
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report is still being generated or statement processing failed."
        )
        
    return report
