# frontend/components/weather_card.py

import streamlit as st


def render_weather_card(weather: dict):
    """Renders weather data in a styled Streamlit container."""
    if not weather:
        return

    icon_url = f"https://openweathermap.org/img/wn/{weather.get('icon', '01d')}@2x.png"

    with st.container(border=True):
        col1, col2 = st.columns([1, 3])
        with col1:
            st.image(icon_url, width=80)
        with col2:
            st.markdown(f"### {weather.get('temperature')}°C — {weather.get('city')}")
            st.caption(weather.get("description", ""))
            st.caption(
                f"Feels like {weather.get('feels_like')}°C  •  "
                f"Humidity {weather.get('humidity')}%  •  "
                f"Wind {weather.get('wind_speed')} m/s"
            )
