import json
from pydantic import BaseModel, Field
from typing import List
from app.agents.base import BaseAgent
from google.genai import types

class BudgetRecommendationItem(BaseModel):
    category: str = Field(description="The spending category name")
    current_amount: float = Field(description="The user's current spending in this category")
    recommended_cap: float = Field(description="The recommended monthly cap for this category")
    justification: str = Field(description="Brief justification for this recommendation")

class BudgetPlanningResponse(BaseModel):
    recommendations: List[BudgetRecommendationItem] = Field(description="Recommended limits for main spending categories")
    savings_target: float = Field(description="Recommended monthly savings target amount")
    budget_advice: str = Field(description="A brief summary of general advice for the user's budget structure")

class BudgetAgent(BaseAgent):
    def plan_budget(self, total_income: float, spending_summary: dict) -> BudgetPlanningResponse:
        """
        Takes total income and category-wise spending and plans a recommended monthly budget.
        """
        summary_str = "\n".join([f"- {cat}: {amt}" for cat, amt in spending_summary.items()])
        
        prompt = (
            "You are a Budget Planning Agent. Analyze the user's monthly income and expenses to suggest budget targets.\n"
            f"Monthly Income: {total_income}\n"
            f"Current Categorized Expenses:\n{summary_str}\n\n"
            "Apply personal finance rules (e.g. 50/30/20 rule: 50% needs, 30% wants, 20% savings) to make sensible suggestions. "
            "Suggest concrete, actionable monthly spending limits (caps) for discretionary categories like Dining Out, Entertainment, and Shopping. "
            "Provide savings target amounts and advice on how they can optimize their cash flow.\n\n"
            "Return the recommendations in the requested JSON structure."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=BudgetPlanningResponse,
                    temperature=0.1
                )
            )
            
            raw_json = response.text
            parsed_data = json.loads(raw_json)
            
            validated = BudgetPlanningResponse(**parsed_data)
            return validated
            
        except Exception as e:
            print(f"Error in BudgetAgent: {str(e)}")
            # Safe default fallback
            return BudgetPlanningResponse(
                recommendations=[],
                savings_target=total_income * 0.2,
                budget_advice="Aim to save 20% of your income and keep discretionary spending under control."
            )
