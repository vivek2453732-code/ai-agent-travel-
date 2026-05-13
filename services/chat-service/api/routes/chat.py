# services/chat-service/api/routes/chat.py

from fastapi import APIRouter, HTTPException
from models.request_models import ChatRequest
from models.response_models import AgentResponse
from agents.master_agent import MasterAgent
from services.storage_service import StorageService
from utils.logger import setup_logger
import uuid

router = APIRouter()
logger = setup_logger(__name__)


@router.post("/chat", response_model=AgentResponse)
async def chat(request: ChatRequest):
    """
    Main orchestration endpoint. Receives user query, runs the LangGraph
    Master Agent, which in turn calls Weather Service and Places Service.
    """
    try:
        session_id = request.session_id or str(uuid.uuid4())
        logger.info(f"[{session_id}] Query: '{request.query}' | City: {request.city}")

        agent = MasterAgent()
        response = await agent.run(
            query=request.query,
            city=request.city,
            latitude=request.latitude,
            longitude=request.longitude,
            session_id=session_id,
        )

        await StorageService.save_search({
            "session_id": session_id,
            "query": request.query,
            "city": request.city,
            "intent": response.intent,
            "tools_used": response.tools_used,
        })

        return response

    except Exception as e:
        logger.error(f"Chat endpoint error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")
