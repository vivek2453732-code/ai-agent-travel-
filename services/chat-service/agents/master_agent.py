# services/chat-service/agents/master_agent.py

import os
import json
from typing import Annotated, TypedDict, List, Optional
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from tools.weather_tool import weather_tool
from tools.hotel_tool import hotel_tool
from tools.restaurant_tool import restaurant_tool
from models.response_models import AgentResponse, WeatherData, HotelData, RestaurantData
from utils.logger import setup_logger

logger = setup_logger(__name__)

SYSTEM_PROMPT = """You are an AI travel assistant helping users find hotels, restaurants,
and weather information in their current city.

You have access to three tools:
- weather_tool: Get current weather for a city
- hotel_tool: Find nearby hotels given lat/lon
- restaurant_tool: Find nearby restaurants given lat/lon, with optional cuisine filter

RULES:
1. Always use the user's coordinates when provided.
2. For multi-step queries like "restaurants near my hotel", first call hotel_tool,
   then use the first hotel's coordinates to call restaurant_tool.
3. Once you have gathered all needed information, respond ONLY with a JSON object
   in this exact format (no markdown, no extra text):
{
  "message": "Natural language summary for the user",
  "intent": "weather|hotels|restaurants|restaurants_near_hotel|multi",
  "tools_used": ["list", "of", "tools", "called"],
  "weather": null or {...weather fields...},
  "hotels": null or [...hotel objects...],
  "restaurants": null or [...restaurant objects...]
}
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    city: str
    latitude: Optional[float]
    longitude: Optional[float]
    session_id: str
    tools_used: List[str]


class MasterAgent:

    def __init__(self):
        self.tools = [weather_tool, hotel_tool, restaurant_tool]
        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0,
        ).bind_tools(self.tools)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)
        graph.add_node("agent_node", self._agent_node)
        graph.add_node("tool_node", ToolNode(self.tools))
        graph.set_entry_point("agent_node")
        graph.add_conditional_edges("agent_node", self._should_continue)
        graph.add_edge("tool_node", "agent_node")
        return graph.compile()

    def _agent_node(self, state: AgentState) -> dict:
        logger.info(f"[{state['session_id']}] agent_node: {len(state['messages'])} messages")
        response = self.llm.invoke(state["messages"])

        tools_used = state.get("tools_used", [])
        if hasattr(response, "tool_calls") and response.tool_calls:
            called = [tc["name"] for tc in response.tool_calls]
            tools_used = list(set(tools_used + called))
            logger.info(f"[{state['session_id']}] Routing to tool_node. Tools: {called}")

        return {"messages": [response], "tools_used": tools_used}

    def _should_continue(self, state: AgentState) -> str:
        last = state["messages"][-1]
        if hasattr(last, "tool_calls") and last.tool_calls:
            return "tool_node"
        return END

    def _parse_final_response(self, state: AgentState, session_id: str) -> AgentResponse:
        last_message = state["messages"][-1]
        content = last_message.content

        try:
            clean = content.strip().replace("```json", "").replace("```", "").strip()
            data = json.loads(clean)

            weather = WeatherData(**data["weather"]) if data.get("weather") else None
            hotels = [HotelData(**h) for h in data["hotels"]] if data.get("hotels") else None
            restaurants = [RestaurantData(**r) for r in data["restaurants"]] if data.get("restaurants") else None

            return AgentResponse(
                message=data.get("message", content),
                intent=data.get("intent", "unknown"),
                tools_used=state.get("tools_used", []),
                weather=weather,
                hotels=hotels,
                restaurants=restaurants,
                session_id=session_id,
            )

        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"JSON parse fallback: {e}")
            return AgentResponse(
                message=content,
                intent="unknown",
                tools_used=state.get("tools_used", []),
                session_id=session_id,
            )

    async def run(
        self,
        query: str,
        city: str,
        latitude: Optional[float],
        longitude: Optional[float],
        session_id: str,
    ) -> AgentResponse:
        logger.info(f"[{session_id}] Starting LangGraph run for: '{query}'")

        location_context = f"[User is in {city}"
        if latitude and longitude:
            location_context += f" at coordinates ({latitude:.4f}, {longitude:.4f})"
        location_context += f"] {query}"

        initial_state: AgentState = {
            "messages": [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=location_context),
            ],
            "city": city,
            "latitude": latitude,
            "longitude": longitude,
            "session_id": session_id,
            "tools_used": [],
        }

        final_state = await self.graph.ainvoke(initial_state, {"recursion_limit": 10})
        return self._parse_final_response(final_state, session_id)
