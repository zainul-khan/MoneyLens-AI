import json
from pydantic import BaseModel, Field
from typing import List, Dict
from app.agents.base import BaseAgent
from google.genai import types


class VulnerableTransactionFlag(BaseModel):
    index: int = Field(description="The 0-based index of the transaction in the input list")
    description: str = Field(description="The transaction description as given in the input")
    amount: float = Field(description="The transaction amount")
    flag_type: str = Field(
        description=(
            "One of: 'Gambling', 'Payday/Instant Loan', 'Buy Now Pay Later', "
            "'High-Risk Crypto/Speculative Trading', 'Excessive/Frequent Cash Withdrawal', "
            "'Pawn or Gold Loan', 'Lottery', 'Other Vulnerable Spending'"
        )
    )
    risk_level: str = Field(description="Must be 'Low', 'Medium', or 'High'")
    reasoning: str = Field(description="One or two sentences explaining why this transaction was flagged")


class RiskAssessmentResponse(BaseModel):
    has_risk: bool = Field(description="True if one or more gambling or vulnerable transactions were found")
    overall_risk_level: str = Field(description="Must be 'None', 'Low', 'Medium', or 'High'")
    flagged_transactions: List[VulnerableTransactionFlag] = Field(default_factory=list)
    alert_message: str = Field(
        description=(
            "A direct, non-judgmental message written to the user. If risk was found, explain in plain terms why "
            "this spending pattern is risky in the long run (chasing losses, debt spirals, compounding interest, "
            "financial precarity) and gently point them toward the listed support resources. If no risk was found, "
            "give a short, warm, encouraging note confirming healthy spending patterns."
        )
    )
    support_resources: List[str] = Field(
        default_factory=list,
        description=(
            "Names of well-established, real gambling-support or debt-support organizations to mention "
            "(e.g. 'Gamblers Anonymous', 'BeGambleAware', 'GamCare', 'National Council on Problem Gambling'). "
            "Leave this empty if has_risk is false."
        ),
    )


class RiskAgent(BaseAgent):
    def assess_risk(self, transactions: List[Dict]) -> RiskAssessmentResponse:
        """
        Scans transactions for gambling activity and other financially vulnerable
        spending patterns (payday loans, BNPL, speculative crypto, excessive cash
        withdrawals, etc.), and produces a caring alert message for the user.
        """
        tx_list_str = ""
        for idx, tx in enumerate(transactions):
            tx_list_str += f"[{idx}] Date: {tx.get('date')}, Desc: {tx.get('description')}, Amt: {tx.get('amount')}, Type: {tx.get('transaction_type')}\n"

        prompt = (
            "You are a Financial Vulnerability & Gambling Risk Detection Agent. Your job is to protect the user "
            "by spotting transactions that indicate gambling activity or other financially vulnerable spending, "
            "and to explain the risk to them clearly and kindly.\n\n"
            "Review every transaction in the list below and look for these categories. Examples are illustrative "
            "only — you must also use your own broader knowledge of merchant names, gambling operators, lenders, "
            "and apps worldwide (including regional/non-English brands) to catch matches not listed here:\n\n"
            "1. Gambling — betting, casino, poker, fantasy sports, lottery, and similar operators. "
            "Example brand patterns: Bet365, Betway, Betfair, William Hill, Paddy Power, 1xBet, bet9ja, "
            "DraftKings, FanDuel, PokerStars, Dream11, MPL (Mobile Premier League), RummyCircle, Lottoland, "
            "or any merchant description containing words like 'bet', 'casino', 'poker', 'lottery', 'rummy', 'odds'.\n"
            "2. Payday / instant loan apps — short-term, high-interest borrowing. Example patterns: CASHe, "
            "EarlySalary, MoneyTap, Branch, Dave, Brigit, or descriptions mentioning 'payday loan', 'instant loan', "
            "'salary advance'.\n"
            "3. Buy-Now-Pay-Later — Example patterns: Klarna, Afterpay, Affirm, LazyPay, Slice, Simpl, ZestMoney.\n"
            "4. High-risk speculative crypto trading — large or frequent transfers to crypto exchanges "
            "(e.g. Binance, WazirX, CoinDCX, Coinbase) that look speculative rather than a routine, modest "
            "investment.\n"
            "5. Excessive or frequent cash withdrawals — a pattern of many ATM withdrawals in a short window, "
            "which can mask discretionary or compulsive spending.\n"
            "6. Pawn shops or gold loans, and lottery ticket purchases.\n"
            "7. Any other transaction pattern that, from your own knowledge of personal finance risk, indicates "
            "financial vulnerability or compulsive/high-risk spending — flag it under 'Other Vulnerable Spending' "
            "and explain why.\n\n"
            f"Transactions list:\n{tx_list_str}\n"
            "For every transaction you flag, include its index, description, amount, the flag type, a risk level, "
            "and a short reason.\n\n"
            "Then write an alert_message directly to the user:\n"
            "- If you found risky transactions: explain plainly why this is not good for them in the long run "
            "(e.g. chasing losses, compounding debt, eroding savings), without being preachy or shaming. "
            "Mention 2-4 real, well-known support organizations by name in support_resources (e.g. 'Gamblers "
            "Anonymous', 'BeGambleAware', 'GamCare', 'National Council on Problem Gambling'). Do not invent or "
            "guess specific phone numbers or local helpline numbers — just name the organizations and suggest the "
            "user search for their country's official problem-gambling or debt-support helpline.\n"
            "- If you found nothing concerning: set has_risk to false, overall_risk_level to 'None', leave "
            "flagged_transactions and support_resources empty, and write a short, warm message confirming their "
            "spending looks healthy with no gambling or high-risk vulnerable transactions detected.\n\n"
            "Return everything in the requested JSON structure."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=RiskAssessmentResponse,
                    temperature=0.1,
                ),
            )

            raw_json = response.text
            parsed_data = json.loads(raw_json)

            validated = RiskAssessmentResponse(**parsed_data)
            return validated

        except Exception as e:
            print(f"Error in RiskAgent: {str(e)}")
            # Safe fallback — do NOT claim the user is "healthy" when the check itself failed.
            return RiskAssessmentResponse(
                has_risk=False,
                overall_risk_level="None",
                flagged_transactions=[],
                alert_message=(
                    "We couldn't complete the gambling/vulnerability check on this statement this time. "
                    "Please review your transactions manually, or try reprocessing this statement."
                ),
                support_resources=[],
            )