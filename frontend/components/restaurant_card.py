# frontend/components/restaurant_card.py

import streamlit as st

PRICE_LABELS = {1: "$", 2: "$$", 3: "$$$", 4: "$$$$"}


def render_restaurant_card(restaurant: dict):
    """Renders a single restaurant in a Streamlit container."""
    maps_url = (
        f"https://www.google.com/maps/search/?api=1"
        f"&query={restaurant.get('latitude')},{restaurant.get('longitude')}"
    )

    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{restaurant.get('name', 'Unknown Restaurant')}**")
            st.caption(restaurant.get("address", ""))
            price = PRICE_LABELS.get(restaurant.get("price_level"))
            cuisine = ", ".join(restaurant.get("cuisine_types", [])[:2])
            if price or cuisine:
                st.caption(f"{price or ''} {cuisine}".strip())
            if restaurant.get("open_now") is not None:
                status = "🟢 Open Now" if restaurant["open_now"] else "🔴 Closed"
                st.caption(status)
        with col2:
            if restaurant.get("rating"):
                st.metric("Rating", f"★ {restaurant['rating']}")
            st.link_button("View on Map", maps_url)


def render_restaurant_list(restaurants: list):
    if not restaurants:
        return
    st.markdown("#### 🍽️ Restaurants Found")
    for restaurant in restaurants[:5]:
        render_restaurant_card(restaurant)
