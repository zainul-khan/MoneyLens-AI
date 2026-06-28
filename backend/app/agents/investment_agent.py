import json
from pydantic import BaseModel, Field
from app.agents.base import BaseAgent
from google.genai import types

class InvestmentReadinessResponse(BaseModel):
    readiness_status: str = Field(description="Must be 'Ready', 'Partially Ready', or 'Not Ready'")
    debt_risk: str = Field(description="Must be 'Low', 'Medium', or 'High'")
    monthly_surplus: float = Field(description="The calculated monthly cash surplus (income minus all expenses)")
    recommended_sip: float = Field(description="Recommended monthly SIP (Systematic Investment Plan) amount")
    suggested_emergency_fund_months: int = Field(description="Number of months of expenses to save for emergency fund (e.g. 3 or 6)")
    investment_advice: str = Field(description="A brief description of recommended investment paths (mutual funds, index funds, debt instruments)")

class InvestmentAgent(BaseAgent):
    def analyze_investment_readiness(self, total_income: float, total_expenses: float, investments: float) -> InvestmentReadinessResponse:
        """
        Analyzes the financial surplus and recommends investment patterns.
        """
        prompt = (
            "You are an Investment Readiness Agent. Assess the user's investment capacity.\n"
            f"Monthly Income: {total_income}\n"
            f"Monthly Expenses (excluding investments): {total_expenses}\n"
            f"Current Monthly Investments/Savings: {investments}\n\n"
            "Evaluate:\n"
            "1. Readiness Status: 'Ready' if surplus > 20% of income and expenses are covered; "
            "'Partially Ready' if surplus is positive but low; 'Not Ready' if expenses exceed income.\n"
            "2. Debt Risk: 'High' if expenses are close to/exceed income with little to no savings; otherwise 'Medium' or 'Low'.\n"
            "3. Suggested Emergency Fund Months: How many months of expenses they should hold liquid (normally 6 months for stability, 3 if very secure).\n"
            "4. Recommended SIP: What monthly recurring investment makes sense for their surplus.\n\n"
            "Return the analysis in the requested JSON structure."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=InvestmentReadinessResponse,
                    temperature=0.1
                )
            )
            
            raw_json = response.text
            parsed_data = json.loads(raw_json)
            
            validated = InvestmentReadinessResponse(**parsed_data)
            return validated
            
        except Exception as e:
            print(f"Error in InvestmentAgent: {str(e)}")
            # Safe default fallback
            return InvestmentReadinessResponse(
                readiness_status="Partially Ready",
                debt_risk="Medium",
                monthly_surplus=max(0.0, total_income - total_expenses),
                recommended_sip=0.0,
                suggested_emergency_fund_months=6,
                investment_advice="Focus on establishing a robust cash cushion first."
            )
