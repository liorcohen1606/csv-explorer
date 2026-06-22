"""FastAPI entrypoint - wires routers together and sets up CORS."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# needs to run before llm_service tries to read ANTHROPIC_API_KEY.
# on Render there's no .env file so this just does nothing there - the
# platform injects env vars directly.
load_dotenv()

from app.routers import upload, rows, ask

app = FastAPI(
    title="CSV Explorer API",
    description="Upload a CSV, browse it, and ask natural-language questions about it.",
    version="1.0.0",
)

# browsers block cross-origin requests by default, and in dev the frontend
# (port 5173) and backend (port 8000) count as different origins. reading
# this from env instead of hardcoding so prod can point at the real
# deployed frontend url without touching code.
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, tags=["upload"])
app.include_router(rows.router, tags=["rows"])
app.include_router(ask.router, tags=["ask"])


@app.get("/health")
def health_check():
    # lets Render (or me) check the service is actually up
    return {"status": "ok"}
