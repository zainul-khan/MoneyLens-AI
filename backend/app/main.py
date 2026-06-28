from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base

# Import models to register them on Base
from app.models.user import User
from app.models.statement import BankStatement, Transaction
from app.models.report import FinancialReport

# Import routers
from app.routes.auth import router as auth_router
from app.routes.statements import router as statement_router
from app.routes.reports import router as report_router

# Auto create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="WealthLens AI Backend",
    description="Multi-agent personal financial health assistant.",
    version="1.0.0"
)

# CORS Setup
origins = [
    "http://localhost:5173",  # React default
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(auth_router, prefix="/api")
app.include_router(statement_router, prefix="/api")
app.include_router(report_router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "wealthlens-backend"}
