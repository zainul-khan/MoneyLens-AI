import hashlib
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.statement import BankStatement
from app.schemas.statement import BankStatementOut
from app.routes.auth import get_current_user
from app.services.pdf_parser import PDFParser
from app.services.agent_orchestrator import AgentOrchestrator

router = APIRouter(prefix="/statements", tags=["Statements"])
orchestrator = AgentOrchestrator()

@router.post("/upload", response_model=BankStatementOut, status_code=status.HTTP_202_ACCEPTED)
async def upload_statement(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF bank statements are supported"
        )
        
    try:
        file_bytes = await file.read()
        
        # 1. Deduplication Check via SHA-256 Hash
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        existing = db.query(BankStatement).filter(
            BankStatement.user_id == current_user.id,
            BankStatement.original_hash == file_hash
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This bank statement has already been uploaded."
            )
            
        # 2. Extract raw text from PDF
        raw_text = PDFParser.extract_text(file_bytes)
        
        # 3. Create Statement record in DB
        statement = BankStatement(
            user_id=current_user.id,
            filename=file.filename,
            original_hash=file_hash,
            status="processing"
        )
        db.add(statement)
        db.commit()
        db.refresh(statement)
        
        # 4. Trigger the multi-agent orchestrator in the background
        background_tasks.add_task(
            orchestrator.run_pipeline,
            db=db,
            statement_id=statement.id,
            raw_text=raw_text
        )
        
        return statement
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during upload: {str(e)}"
        )


@router.get("/", response_model=List[BankStatementOut])
def list_statements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(BankStatement).filter(BankStatement.user_id == current_user.id).all()


@router.get("/{statement_id}", response_model=BankStatementOut)
def get_statement(
    statement_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = db.query(BankStatement).filter(
        BankStatement.id == statement_id,
        BankStatement.user_id == current_user.id
    ).first()
    
    if not statement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Statement not found"
        )
    return statement


@router.post("/{statement_id}/reprocess", response_model=BankStatementOut, status_code=status.HTTP_202_ACCEPTED)
def reprocess_statement(
    statement_id: UUID,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = db.query(BankStatement).filter(
        BankStatement.id == statement_id,
        BankStatement.user_id == current_user.id
    ).first()
    
    if not statement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Statement not found"
        )
        
    # Reset status
    statement.status = "pii_redaction"
    db.commit()
    
    # Trigger orchestrator with pre-sanitized text
    background_tasks.add_task(
        orchestrator.run_pipeline,
        db=db,
        statement_id=statement.id,
        raw_text=None
    )
    
    return statement


@router.delete("/{statement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_statement(
    statement_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = db.query(BankStatement).filter(
        BankStatement.id == statement_id,
        BankStatement.user_id == current_user.id
    ).first()
    
    if not statement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Statement not found"
        )
        
    db.delete(statement)
    db.commit()
    return

