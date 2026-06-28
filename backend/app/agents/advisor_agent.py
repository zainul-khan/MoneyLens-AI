from app.agents.base import BaseAgent
from google.genai import types

class AdvisorAgent(BaseAgent):
    def generate_report(
        self,
        health_score: int,
        reasoning: str,
        spending_summary: dict,
        budget_advice: str,
        budget_recs: list,
        investment_status: str,
        investment_advice: str,
        sip_calculation: dict,
        emergency_calculation: dict,
        risk_assessment: dict
    ) -> str:
        """
        Synthesizes financial data and calculations into a beautifully structured Markdown report.
        """
        # Format the budget recommendations into a GFM markdown table
        budget_str = "| Category | Current Spending | Recommended Cap | Action/Justification |\n"
        budget_str += "| :--- | :---: | :---: | :--- |\n"
        for rec in budget_recs:
            budget_str += f"| **{rec.get('category')}** | ${rec.get('current_amount'):.2f} | ${rec.get('recommended_cap'):.2f} | {rec.get('justification')} |\n"

        # Format calculations
        sip_str = (
            "| Period | Monthly Contribution | Total Invested | Projected Wealth Gain | Projected Future Value |\n"
            "| :--- | :---: | :---: | :---: | :---: |\n"
            f"| Monthly | ${sip_calculation.get('total_invested') / sip_calculation.get('months'):.2f} | - | - | - |\n"
            f"| **Cumulative ({sip_calculation.get('months') // 12} Years)** | - | ${sip_calculation.get('total_invested'):,.2f} | ${sip_calculation.get('wealth_gain'):,.2f} | ${sip_calculation.get('future_value'):,.2f} |"
        )
        
        emergency_str = (
            "| Milestone | Target Coverage | Suggested Fund Amount |\n"
            "| :--- | :---: | :---: |\n"
            f"| Starter Fund (30%) | ~1.8 Months | ${emergency_calculation.get('milestones', {}).get('starter_fund_30pct'):,.2f} |\n"
            f"| Midway Fund (60%) | ~3.6 Months | ${emergency_calculation.get('milestones', {}).get('midway_fund_60pct'):,.2f} |\n"
            f"| **Fully Funded (100%)** | **{emergency_calculation.get('coverage_months')} Months** | **${emergency_calculation.get('milestones', {}).get('fully_funded'):,.2f}** |"
        )


        # Format the gambling/vulnerability risk assessment
        if risk_assessment.get("has_risk"):
            flagged_str = "\n".join(
                f"- **{item.get('flag_type')}** ({item.get('risk_level')} risk): {item.get('description')} "
                f"(${item.get('amount'):.2f}) — {item.get('reasoning')}"
                for item in risk_assessment.get("flagged_transactions", [])
            )
            resources_str = ", ".join(risk_assessment.get("support_resources", [])) or "N/A"
            risk_str = (
                f"Overall Risk Level: {risk_assessment.get('overall_risk_level')}\n"
                f"Flagged Transactions:\n{flagged_str}\n"
                f"Alert Message To Include: {risk_assessment.get('alert_message')}\n"
                f"Support Resources To Mention By Name: {resources_str}"
            )
        else:
            risk_str = f"No gambling or vulnerable transactions detected. Note to include: {risk_assessment.get('alert_message')}"

        prompt = (
            "You are WealthLens AI, a premium personal financial health advisor agent.\n"
            "Generate a comprehensive, highly professional, and empathetic financial health report in Markdown. "
            "Use tables, bold highlights, blockquotes, and clean headings to make the report look visually stunning.\n\n"
            "Here is the synthesized data you MUST include:\n"
            f"1. **Financial Health Score**: {health_score}/100\n"
            f"2. **Health Score Explanation**: {reasoning}\n"
            f"3. **Current Categorized Spending**: {spending_summary}\n"
            f"4. **Budget Target Recommendations**:\n{budget_str}\n"
            f"5. **Budget Advice Summary**: {budget_advice}\n"
            f"6. **Investment Readiness Status**: {investment_status}\n"
            f"7. **Investment Advice**: {investment_advice}\n"
            f"8. **Calculated SIP Projection**:\n{sip_str}\n"
            f"9. **Calculated Emergency Fund Milestones**:\n{emergency_str}\n"
            f"10. **Gambling & Vulnerable Spending Check**:\n{risk_str}\n\n"
            "Format the report with the following sections:\n"
            "- # Executive Summary (Showcase the Health Score proudly)\n"
            "- # Spending Analysis (Provide insights on category totals)\n"
            "- # Budget Restructuring Plan (Present a clear action plan)\n"
            "- # Investment & Savings Strategy (Incorporate the SIP and Emergency Fund calculations)\n"
            "- # Gambling & Vulnerable Spending Check (Use the supplied alert message and data. If risk was found, "
            "be direct but caring about the long-term harm and name the support resources supplied. If none was "
            "found, briefly and warmly reassure the user.)\n"
            "- # Final Recommendations (Top 3 immediate actions to take)\n\n"
            "Do not include any placeholder text. Write directly to the user in a helpful, coaching tone."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3
                )
            )
            return response.text
        except Exception as e:
            return f"Error generating final report: {str(e)}"