# frontend/app.py

import streamlit as st
import uuid
from dotenv import load_dotenv
from api.travel_api import send_chat
from components.weather_card import render_weather_card
from components.hotel_card import render_hotel_list
from components.restaurant_card import render_restaurant_list

load_dotenv()

# ── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title="AI Travel Assistant",
    page_icon="✈️",
    layout="centered",
)

# ── Session State ──────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# ── Constants ──────────────────────────────────────────────
CITY = "Jaipur"
COORDS = {"latitude": 26.9124, "longitude": 75.7873}

# ── Header ─────────────────────────────────────────────────
st.title("✈️ AI Travel Assistant")
st.caption(f"Currently in: **{CITY}** | Powered by LangGraph + Groq + Amazon Location Service")

st.divider()

# ── Suggested Queries ──────────────────────────────────────
st.markdown("**Try asking:**")
suggestions = [
    "What's the weather today?",
    "Find nearby hotels",
    "Best restaurants near me",
    "Find restaurants near my hotel",
]
cols = st.columns(len(suggestions))
for col, suggestion in zip(cols, suggestions):
    if col.button(suggestion, use_container_width=True):
        st.session_state.pending_query = suggestion

st.divider()

# ── Message History ─────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        data = msg.get("data")
        if data:
            if data.get("weather"):
                render_weather_card(data["weather"])
            if data.get("hotels"):
                render_hotel_list(data["hotels"])
            if data.get("restaurants"):
                render_restaurant_list(data["restaurants"])

# ── Handle Suggestion Button Click ─────────────────────────
if "pending_query" in st.session_state:
    user_query = st.session_state.pop("pending_query")
    st.session_state.messages.append({"role": "user", "content": user_query, "data": None})
    st.rerun()

# ── Chat Input ──────────────────────────────────────────────
user_input = st.chat_input("Ask me anything about your destination...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input, "data": None})

    with st.spinner("Agent is thinking..."):
        try:
            response = send_chat(
                query=user_input,
                city=CITY,
                latitude=COORDS["latitude"],
                longitude=COORDS["longitude"],
                session_id=st.session_state.session_id,
            )

            assistant_message = {
                "role": "assistant",
                "content": response.get("message", "Here are the results."),
                "data": {
                    "weather": response.get("weather"),
                    "hotels": response.get("hotels"),
                    "restaurants": response.get("restaurants"),
                },
            }
            st.session_state.messages.append(assistant_message)

        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Sorry, I encountered an error: {str(e)}",
                "data": None,
            })

    st.rerun()
