# WealthLens AI 📊

WealthLens AI is a premium personal financial health AI assistant built for the **AI Agents: Intensive Vibe Coding** Capstone competition. It securely parses bank statements, redacts sensitive customer PII locally, and uses a multi-agent backend orchestrator alongside a custom FastMCP computation server to generate a detailed personal financial report and interactive budget visualizations.

---

## Key Features

1. **🔒 Local PII Security Sanitization**: Before bank statements are sent to Gemini, account numbers, email addresses, phone numbers, UPI IDs, and Indian IFSC codes are scrubbed locally.
2. **🤖 Multi-Agent Orchestrator Pipeline**:
   - **Extraction Agent**: Formats raw statement text into a clean database transaction schema using Gemini Structured Output.
   - **Spending Agent**: Categorizes transaction items and calculates a baseline Financial Health Score.
   - **Budget Agent**: Suggests optimized monthly budgets and limits using the 50/30/20 rule.
   - **Investment Agent**: Assesses savings rates and recommends monthly SIP contributions.
   - **Final Advisor Agent**: Integrates exact calculations from the FastMCP server and compiles a narrative report.
3. **🔌 Custom FastMCP Server**: Operates as a microservice running over Server-Sent Events (SSE). Exposes mathematical functions (`calculate_sip`, `calculate_emi`, `calculate_emergency_fund`) called directly by the AI pipeline to prevent mathematical hallucinations.
4. **📊 Rich Interactive Dashboard**: Built in React with vanilla CSS glassmorphic panels and responsive Recharts components visualizing budget limits and spending breakdowns.

---

## Architecture Flow

```
[User] -> [React + Vite Frontend] -> [FastAPI Backend] -> [PostgreSQL]
                                            |
                                  (1) Redacts PII locally
                                  (2) Extracts Transactions (Gemini)
                                  (3) Categorizes & Scores (Gemini)
                                  (4) Executes FastMCP Tools (calculate_sip/emi/fund)
                                  (5) Compiles Markdown Report (Gemini)
                                            |
                                   [FastMCP SSE Server]
```

---

## Quick Start (Docker Compose)

### 1. Configure Environment
Create a `.env` file in the root directory:
```bash
GEMINI_API_KEY=your_actual_gemini_api_key
```

### 2. Launch Services
Spin up PostgreSQL, the FastMCP server, and the FastAPI backend using Docker Compose:
```bash
docker-compose up --build
```
* The React frontend is set up to run locally. To install and run the frontend:
  ```bash
  cd frontend
  npm install
  npm run dev
  ```
* Open [http://localhost:5173](http://localhost:5173) in your browser.
* Register a new user, log in, and drag & drop a PDF bank statement to watch the agent pipeline execute!
