import json
from pydantic import BaseModel, Field
from typing import List, Dict
from app.agents.base import BaseAgent
from google.genai import types

class TransactionCategoryItem(BaseModel):
    index: int = Field(description="The 0-based index of the transaction in the input list")
    category: str = Field(description="Assigned category: 'Rent/Housing', 'Groceries', 'Utilities', 'Dining Out', 'Entertainment', 'Shopping', 'Transport', 'Healthcare', 'Investments/Savings', 'Salary/Income', 'Other'")

class SpendingAnalysisResponse(BaseModel):
    categories: List[TransactionCategoryItem] = Field(description="Category mapping for every transaction in the input list")
    health_score: int = Field(description="Financial health score between 1 and 100 based on transaction patterns")
    reasoning_for_score: str = Field(description="Brief explanation of how the health score was determined")

class SpendingAgent(BaseAgent):
    def analyze_spending(self, transactions: List[Dict]) -> SpendingAnalysisResponse:
        """
        Categorizes transactions and returns an overall health score.
        """
        # Prepare list for prompt
        tx_list_str = ""
        for idx, tx in enumerate(transactions):
            tx_list_str += f"[{idx}] Date: {tx.get('date')}, Desc: {tx.get('description')}, Amt: {tx.get('amount')}, Type: {tx.get('transaction_type')}\n"

        prompt = (
            "You are a Spending Analysis Agent. Categorize the list of transactions provided below.\n"
            "Use only these categories: 'Rent/Housing', 'Groceries', 'Utilities', 'Dining Out', "
            "'Entertainment', 'Shopping', 'Transport', 'Healthcare', 'Investments/Savings', 'Salary/Income', 'Other'.\n\n"
            "Also, compute a Financial Health Score from 1 to 100 based on these transactions. Criteria:\n"
            "- High investment/savings rates and low debt or discretionary spending relative to income yields a higher score (80+).\n"
            "- Overspending (expenses exceeding credit/income) yields a lower score (<50).\n"
            "- Essential categories like rent and utilities are expected, but high discretionary categories (shopping, dining out, entertainment) should be flagged.\n\n"
            f"Transactions list:\n{tx_list_str}\n"
            "Return the list of category assignments (mapping to each index) and the health score in the requested JSON structure."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SpendingAnalysisResponse,
                    temperature=0.1
                )
            )
            
            raw_json = response.text
            parsed_data = json.loads(raw_json)
            
            validated = SpendingAnalysisResponse(**parsed_data)
            return validated
            
        except Exception as e:
            print(f"Error in SpendingAgent: {str(e)}")
            # Safe fallback
            fallback_categories = [
                TransactionCategoryItem(index=i, category="Other") 
                for i in range(len(transactions))
            ]
            return SpendingAnalysisResponse(
                categories=fallback_categories,
                health_score=50,
                reasoning_for_score="Fallback calculation due to processing error."
            )
