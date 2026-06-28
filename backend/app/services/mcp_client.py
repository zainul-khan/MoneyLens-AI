import os
import json
import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client
from app.config import settings

class MCPClient:
    def __init__(self):
        self.server_url = settings.MCP_SERVER_URL


    async def call_tool(self, tool_name: str, arguments: dict) -> dict:
        """
        Connects to the FastMCP server, calls a tool, and returns the result.
        Falls back to local calculations if the server is unreachable.
        """
        try:
            # Connect over Server-Sent Events (SSE)
            async with sse_client(self.server_url) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    result = await session.call_tool(tool_name, arguments)
                    
                    if result and result.content:
                        # FastMCP returns a JSON string in the text field of the first content block
                        text_data = result.content[0].text
                        return json.loads(text_data)
                    raise ValueError("Empty response from MCP tool")
                    
        except Exception as e:
            print(f"MCP Client warning: Failed to reach MCP server at {self.server_url} ({str(e)}). Using local fallback.")
            return self._local_fallback(tool_name, arguments)

    def _local_fallback(self, tool_name: str, arguments: dict) -> dict:
        """
        Local fallback calculation implementations in case the MCP server is offline.
        """
        if tool_name == "calculate_emi":
            p = arguments.get("principal", 0.0)
            rate = arguments.get("rate_annual", 0.0)
            years = arguments.get("tenure_years", 0)
            
            r = (rate / 12) / 100
            n = years * 12
            if r == 0:
                emi = p / n
            else:
                emi = (p * r * (1 + r)**n) / ((1 + r)**n - 1)
            total = emi * n
            return {
                "monthly_emi": round(emi, 2),
                "principal": round(p, 2),
                "total_interest": round(total - p, 2),
                "total_payment": round(total, 2),
                "tenure_months": n
            }
            
        elif tool_name == "calculate_sip":
            p = arguments.get("monthly_investment", 0.0)
            rate = arguments.get("expected_return_annual", 0.0)
            years = arguments.get("time_period_years", 0)
            
            i = (rate / 12) / 100
            n = years * 12
            if i == 0:
                fv = p * n
            else:
                fv = p * (((1 + i)**n - 1) / i) * (1 + i)
            invested = p * n
            return {
                "future_value": round(fv, 2),
                "total_invested": round(invested, 2),
                "wealth_gain": round(fv - invested, 2),
                "months": n
            }
            
        elif tool_name == "calculate_emergency_fund":
            expenses = arguments.get("monthly_expenses", 0.0)
            months = arguments.get("coverage_months", 6)
            target = expenses * months
            return {
                "target_amount": round(target, 2),
                "coverage_months": months,
                "milestones": {
                    "starter_fund_30pct": round(target * 0.3, 2),
                    "midway_fund_60pct": round(target * 0.6, 2),
                    "fully_funded": round(target, 2)
                }
            }
            
        return {"error": "Unknown tool and no fallback available"}
