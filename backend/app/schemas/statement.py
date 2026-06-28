from pydantic import BaseModel
from datetime import datetime, date
from uuid import UUID
from typing import List, Optional

class TransactionOut(BaseModel):
    id: UUID
    date: date
    description: str
    amount: float
    transaction_type: str
    category: str

    class Config:
        from_attributes = True

class BankStatementOut(BaseModel):
    id: UUID
    filename: str
    status: str
    created_at: datetime
    transactions: List[TransactionOut] = []

    class Config:
        from_attributes = True
