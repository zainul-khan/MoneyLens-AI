import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class FinancialReport(Base):
    __tablename__ = "financial_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    statement_id = Column(UUID(as_uuid=True), ForeignKey("bank_statements.id", ondelete="CASCADE"), nullable=False)
    health_score = Column(Integer, nullable=False)
    spending_summary = Column(JSON, nullable=False)  # Category-wise spending
    budget_recommendations = Column(JSON, nullable=False)  # Recommended budget caps
    investment_readiness = Column(JSON, nullable=False)  # SIP/EMI surplus analysis
    full_report_markdown = Column(String, nullable=False)  # Full AI Advisor report
    risk_alert = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    statement = relationship("BankStatement", back_populates="reports")
