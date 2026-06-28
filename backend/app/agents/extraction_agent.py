import json
from pydantic import BaseModel, Field
from typing import List
from app.agents.base import BaseAgent
from google.genai import types

class ExtractedTransaction(BaseModel):
    date: str = Field(description="Transaction date in YYYY-MM-DD format")
    description: str = Field(description="Cleaned description of the transaction (exclude raw technical codes where possible)")
    amount: float = Field(description="Transaction amount (always positive numerical value)")
    transaction_type: str = Field(description="Must be either 'debit' for expense/outflow or 'credit' for income/inflow")

class TransactionExtractionResponse(BaseModel):
    transactions: List[ExtractedTransaction]

class ExtractionAgent(BaseAgent):
    def extract_transactions(self, sanitized_text: str) -> List[ExtractedTransaction]:
        """
        Parses bank statement text and extracts list of transactions.
        """
        print(f"[ExtractionAgent] Starting PDF transaction extraction. Text snippet: {sanitized_text[:100]}...")
        prompt = (

            "You are an expert financial data extraction agent. "
            "Analyze the following sanitized bank statement text and extract all transactions. "
            "For each transaction, extract the date (format: YYYY-MM-DD), transaction description, "
            "amount (always positive), and the type (must be 'debit' for payments/withdrawals/expenses, "
            "and 'credit' for salary/deposits/refunds/inflows).\n\n"
            f"Sanitized Bank Statement Content:\n{sanitized_text}\n\n"
            "Return the list of transactions in the requested JSON structure."
        )

        try:
            # We configure the request to use structured JSON output matching our Pydantic model
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=TransactionExtractionResponse,
                    temperature=0.1
                )
            )
            
            # The response text will be a valid JSON matching TransactionExtractionResponse
            raw_json = response.text
            parsed_data = json.loads(raw_json)
            
            # Validate using Pydantic
            validated = TransactionExtractionResponse(**parsed_data)
            print(f"[ExtractionAgent] Extracted {len(validated.transactions)} transactions successfully.")
            return validated.transactions

            
        except Exception as e:
            # Fallback or logging if the API fails
            print(f"Error in ExtractionAgent: {str(e)}")
            return []
