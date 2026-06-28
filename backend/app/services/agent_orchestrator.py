import asyncio
from typing import List
from uuid import UUID
from datetime import datetime

from sqlalchemy.orm import Session
from app.models.statement import BankStatement, Transaction
from app.models.report import FinancialReport

# Services
from app.services.pii_sanitizer import PIISanitizer
from app.services.mcp_client import MCPClient

# Agents
from app.agents.extraction_agent import ExtractionAgent
from app.agents.spending_agent import SpendingAgent
from app.agents.risk_agent import RiskAgent
from app.agents.budget_agent import BudgetAgent
from app.agents.investment_agent import InvestmentAgent
from app.agents.advisor_agent import AdvisorAgent

class AgentOrchestrator:
    def __init__(self):
        self.extraction_agent = ExtractionAgent()
        self.spending_agent = SpendingAgent()
        self.risk_agent = RiskAgent()
        self.budget_agent = BudgetAgent()
        self.investment_agent = InvestmentAgent()
        self.advisor_agent = AdvisorAgent()
        self.mcp_client = MCPClient()

    async def run_pipeline(self, db: Session, statement_id: UUID, raw_text: str = None):
        """
        Runs the end-to-end multi-agent pipeline on a bank statement.
        """
        statement = db.query(BankStatement).filter(BankStatement.id == statement_id).first()
        if not statement:
            raise ValueError("Bank statement not found in database")
            
        try:
            # Clear existing transactions and reports for clean retry slate
            db.query(Transaction).filter(Transaction.statement_id == statement_id).delete()
            db.query(FinancialReport).filter(FinancialReport.statement_id == statement_id).delete()
            db.commit()

            if raw_text:
                # Step 1: Local PII Redaction
                print("Orchestrator: Sanitizing PII...")
                statement.status = "pii_redaction"
                db.commit()
                
                sanitized_text = PIISanitizer.sanitize(raw_text)
                statement.sanitized_text = sanitized_text
                db.commit()
            else:
                print("Orchestrator: Reprocessing using pre-sanitized text...")
                sanitized_text = statement.sanitized_text
                if not sanitized_text:
                    raise ValueError("No pre-sanitized text found to reprocess.")

            db.commit()

            # Step 2: Extraction Agent (Extract transactions from text)
            print("Orchestrator: Extracting transactions via Gemini...")
            statement.status = "extracting_transactions"
            db.commit()
            
            extracted_txs = self.extraction_agent.extract_transactions(sanitized_text)
            
            if not extracted_txs:
                raise ValueError("Extraction agent failed to identify any transactions.")


            # Step 3: Save Transactions to DB
            print(f"Orchestrator: Saving {len(extracted_txs)} transactions to DB...")
            db_transactions = []
            for tx in extracted_txs:
                # Convert date string to date object
                try:
                    tx_date = datetime.strptime(tx.date, "%Y-%m-%d").date()
                except Exception:
                    tx_date = datetime.utcnow().date()
                    
                db_tx = Transaction(
                    statement_id=statement_id,
                    date=tx_date,
                    description=tx.description,
                    amount=tx.amount,
                    transaction_type=tx.transaction_type.lower()
                )
                db.add(db_tx)
                db_transactions.append(db_tx)
            
            db.commit()

            # Format transactions list for downstream agents
            txs_list = [
                {
                    "date": str(tx.date),
                    "description": tx.description,
                    "amount": float(tx.amount),
                    "transaction_type": tx.transaction_type
                }
                for tx in db_transactions
            ]

            # Step 4: Spending Agent (Categorize & Health Score)
            print("Orchestrator: Categorizing spending...")
            statement.status = "analyzing_spending"
            db.commit()
            
            spending_res = self.spending_agent.analyze_spending(txs_list)

            # Step 4b: Risk Agent (Gambling & vulnerable-spending detection)
            print("Orchestrator: Checking for gambling and vulnerable transactions...")
            risk_res = self.risk_agent.assess_risk(txs_list)
            
            # Update transactions in DB with categories
            category_totals = {}
            total_income = 0.0
            total_expenses = 0.0
            total_investments = 0.0
            
            for item in spending_res.categories:
                idx = item.index
                if idx < len(db_transactions):
                    db_tx = db_transactions[idx]
                    db_tx.category = item.category
                    
                    # Accumulate totals
                    amt = float(db_tx.amount)
                    cat = item.category
                    
                    if db_tx.transaction_type == "credit":
                        total_income += amt
                        if cat == "Salary/Income":
                            category_totals[cat] = category_totals.get(cat, 0.0) + amt
                    else:
                        total_expenses += amt
                        if cat == "Investments/Savings":
                            total_investments += amt
                        category_totals[cat] = category_totals.get(cat, 0.0) + amt

            db.commit()

            # Ensure we have clean default categories if none
            if not category_totals:
                category_totals = {"Other": total_expenses}

            # Step 5: Budget Agent (Personalized budget planning)
            print("Orchestrator: Formulating budget caps...")
            budget_res = self.budget_agent.plan_budget(total_income, category_totals)

            # Step 6: Investment Agent (Assess readiness status)
            print("Orchestrator: Analyzing investment capacity...")
            invest_res = self.investment_agent.analyze_investment_readiness(
                total_income=total_income,
                total_expenses=total_expenses - total_investments, # Base expenses excluding savings
                investments=total_investments
            )

            # Step 7: Call Custom MCP tools over SSE (or fallbacks)
            print("Orchestrator: Executing FastMCP tools...")
            statement.status = "calculating_metrics"
            db.commit()

            
            # Target SIP monthly contribution is either the agent recommendation or 15% of surplus
            target_sip_contrib = invest_res.recommended_sip if invest_res.recommended_sip > 0 else max(100.0, invest_res.monthly_surplus * 0.5)
            
            # Call SIP calculator tool (12% returns for 10 years)
            sip_calc = await self.mcp_client.call_tool(
                "calculate_sip",
                {
                    "monthly_investment": target_sip_contrib,
                    "expected_return_annual": 12.0,
                    "time_period_years": 10
                }
            )

            # Call Emergency Fund calculator tool (based on monthly essential expenses)
            monthly_essential_expenses = category_totals.get("Rent/Housing", 0.0) + category_totals.get("Utilities", 0.0) + category_totals.get("Groceries", 0.0)
            if monthly_essential_expenses == 0:
                monthly_essential_expenses = max(500.0, total_expenses * 0.5)
                
            emergency_calc = await self.mcp_client.call_tool(
                "calculate_emergency_fund",
                {
                    "monthly_expenses": monthly_essential_expenses,
                    "coverage_months": invest_res.suggested_emergency_fund_months
                }
            )

            # Step 8: Final Advisor Agent (Compile markdown report)
            print("Orchestrator: Generating final financial report...")
            statement.status = "generating_report"
            db.commit()

            
            budget_recs_dict = [
                {
                    "category": item.category,
                    "current_amount": item.current_amount,
                    "recommended_cap": item.recommended_cap,
                    "justification": item.justification
                }
                for item in budget_res.recommendations
            ]

            full_report = self.advisor_agent.generate_report(
                health_score=spending_res.health_score,
                reasoning=spending_res.reasoning_for_score,
                spending_summary=category_totals,
                budget_advice=budget_res.budget_advice,
                budget_recs=budget_recs_dict,
                investment_status=invest_res.readiness_status,
                investment_advice=invest_res.investment_advice,
                sip_calculation=sip_calc,
                emergency_calculation=emergency_calc,
                risk_assessment={
                    "has_risk": risk_res.has_risk,
                    "overall_risk_level": risk_res.overall_risk_level,
                    "flagged_transactions": [item.model_dump() for item in risk_res.flagged_transactions],
                    "alert_message": risk_res.alert_message,
                    "support_resources": risk_res.support_resources
                }
            )

            # Step 9: Save Report to Database
            print("Orchestrator: Saving final report...")
            report_obj = FinancialReport(
                statement_id=statement_id,
                health_score=spending_res.health_score,
                spending_summary=category_totals,
                budget_recommendations={
                    "advice": budget_res.budget_advice,
                    "savings_target": budget_res.savings_target,
                    "items": budget_recs_dict
                },
                investment_readiness={
                    "status": invest_res.readiness_status,
                    "debt_risk": invest_res.debt_risk,
                    "monthly_surplus": invest_res.monthly_surplus,
                    "recommended_sip": invest_res.recommended_sip,
                    "sip_calculation": sip_calc,
                    "emergency_calculation": emergency_calc
                },
                risk_alert={
                    "has_risk": risk_res.has_risk,
                    "overall_risk_level": risk_res.overall_risk_level,
                    "flagged_transactions": [item.model_dump() for item in risk_res.flagged_transactions],
                    "alert_message": risk_res.alert_message,
                    "support_resources": risk_res.support_resources
                },
                full_report_markdown=full_report
            )
            db.add(report_obj)
            
            statement.status = "completed"
            db.commit()
            print("Orchestrator: Pipeline execution completed successfully.")
            
        except Exception as e:
            db.rollback()
            statement.status = "failed"
            db.commit()
            print(f"Orchestrator Error: Pipeline execution failed. {str(e)}")
            raise e