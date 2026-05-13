# services/chat-service/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
import os

from api.routes.chat import router as chat_router
from utils.logger import setup_logger
from services.storage_service import StorageService

load_dotenv()
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Chat Service starting up...")
    await StorageService.initialize_storage()
    logger.info("SQLite storage initialized.")
    yield
    logger.info("Chat Service shutting down.")


app = FastAPI(
    title="Chat Service — AI Travel Assistant",
    description="LangGraph Master Agent orchestrating Weather and Places microservices",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:8501").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api", tags=["Chat"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "chat-service"}
