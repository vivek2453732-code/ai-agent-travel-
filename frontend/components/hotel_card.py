# frontend/components/hotel_card.py

import streamlit as st


def render_hotel_card(hotel: dict):
    """Renders a single hotel in a Streamlit container."""
    maps_url = (
        f"https://www.google.com/maps/search/?api=1"
        f"&query={hotel.get('latitude')},{hotel.get('longitude')}"
    )

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{hotel.get('name', 'Unknown Hotel')}**")
            st.caption(hotel.get("address", ""))
            if hotel.get("open_now") is not None:
                status = "🟢 Open Now" if hotel["open_now"] else "🔴 Closed"
                st.caption(status)
        with col2:
            if hotel.get("rating"):
                st.metric("Rating", f"★ {hotel['rating']}")
            st.link_button("View on Map", maps_url)


def render_hotel_list(hotels: list):
    if not hotels:
        return
    st.markdown("#### 🏨 Hotels Found")
    for hotel in hotels[:5]:
        render_hotel_card(hotel)
