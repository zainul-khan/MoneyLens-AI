import os
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("WealthLens Utilities")

@mcp.tool()
def calculate_emi(principal: float, rate_annual: float, tenure_years: int) -> dict:
    """
    Calculates the Equated Monthly Installment (EMI) for a loan.
    
    Args:
        principal: Loan amount (float)
        rate_annual: Annual interest rate in percentage (e.g. 10.5 for 10.5%)
        tenure_years: Loan tenure in years (int)
    """
    r = (rate_annual / 12) / 100
    n = tenure_years * 12
    print(f"[FastMCP] Tool Called: calculate_emi | Principal={principal}, Rate={rate_annual}%, Years={tenure_years}")

    
    if r == 0:
        emi = principal / n
    else:
        emi = (principal * r * (1 + r)**n) / ((1 + r)**n - 1)
        
    total_payment = emi * n
    total_interest = total_payment - principal
    
    return {
        "monthly_emi": round(emi, 2),
        "principal": round(principal, 2),
        "total_interest": round(total_interest, 2),
        "total_payment": round(total_payment, 2),
        "tenure_months": n
    }

@mcp.tool()
def calculate_sip(monthly_investment: float, expected_return_annual: float, time_period_years: int) -> dict:
    """
    Calculates the future value of a Systematic Investment Plan (SIP).
    
    Args:
        monthly_investment: Monthly SIP contribution (float)
        expected_return_annual: Expected annual rate of return in percentage (e.g. 12.0 for 12%)
        time_period_years: Investment duration in years (int)
    """
    i = (expected_return_annual / 12) / 100
    n = time_period_years * 12
    print(f"[FastMCP] Tool Called: calculate_sip | Monthly={monthly_investment}, Expected Return={expected_return_annual}%, Years={time_period_years}")

    
    # Formula: M = P * [ ((1 + i)^n - 1) / i ] * (1 + i)
    if i == 0:
        future_value = monthly_investment * n
    else:
        future_value = monthly_investment * (((1 + i)**n - 1) / i) * (1 + i)
        
    total_invested = monthly_investment * n
    wealth_gain = future_value - total_invested
    
    return {
        "future_value": round(future_value, 2),
        "total_invested": round(total_invested, 2),
        "wealth_gain": round(wealth_gain, 2),
        "months": n
    }

@mcp.tool()
def calculate_emergency_fund(monthly_expenses: float, coverage_months: int = 6) -> dict:
    """
    Calculates the target emergency fund and sets up milestones.
    
    Args:
        monthly_expenses: Total monthly essential expenses (float)
        coverage_months: Number of months of expenses to cover (default: 6)
    """
    target_amount = monthly_expenses * coverage_months
    print(f"[FastMCP] Tool Called: calculate_emergency_fund | Monthly Expenses={monthly_expenses}, Coverage Months={coverage_months}")

    
    # Suggesting 3 milestones
    return {
        "target_amount": round(target_amount, 2),
        "coverage_months": coverage_months,
        "milestones": {
            "starter_fund_30pct": round(target_amount * 0.3, 2),
            "midway_fund_60pct": round(target_amount * 0.6, 2),
            "fully_funded": round(target_amount, 2)
        }
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8001"))
    # FastMCP exposes mcp.webapp as a Starlette ASGI app
    uvicorn.run(mcp.webapp, host="0.0.0.0", port=port)

