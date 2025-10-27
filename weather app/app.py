# app.py
import streamlit as st
import requests
from datetime import datetime

# ---------------------------
# 🔑 Put your OpenWeather API key here
# ---------------------------
API_KEY = "f527b7587bbe5bd31a71f7c0ba6458a9"  # <-- REPLACE with your API key

# ---------------------------
# Helper functions
# ---------------------------
def get_location():
    """Try to detect city via IP (returns empty string if fails)."""
    try:
        ip_info = requests.get("https://ipinfo.io/json", timeout=5).json()
        return ip_info.get("city", "")
    except:
        return ""

def get_icon_url(icon_code, size=2):
    """Return OpenWeather icon url. size=2 uses @2x."""
    return f"https://openweathermap.org/img/wn/{icon_code}@{size}x.png"

def fetch_current_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    try:
        resp = requests.get(url, timeout=8)
        return resp.json() if resp.status_code == 200 else {"cod": resp.status_code, "message": resp.text}
    except Exception as e:
        return {"cod": "error", "message": str(e)}

def fetch_forecast(city):
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    try:
        resp = requests.get(url, timeout=8)
        return resp.json() if resp.status_code == 200 else {"cod": resp.status_code, "message": resp.text}
    except Exception as e:
        return {"cod": "error", "message": str(e)}

# ---------------------------
# Streamlit UI
# ---------------------------
st.set_page_config(page_title="Real-Time Weather App", page_icon="🌦", layout="centered")
st.title("🌦 Real-Time Weather App")

st.write("Enter city name or leave blank for auto-detect:")
city_input = st.text_input("", placeholder="Type a city (e.g., Delhi) and press Enter")

# Auto-detect if blank
city = city_input.strip()
if not city:
    detected = get_location()
    if detected:
        st.info(f"📍 Auto-detected location: *{detected}*")
        city = detected
    else:
        st.warning("⚠ Could not auto-detect location. Please enter city name manually.")

# Only proceed if we have a city
if city:
    current = fetch_current_weather(city)
    if str(current.get("cod")) == "200":
        # Current weather card
        data = current
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]
        cond = data["weather"][0]["description"].title()
        icon = data["weather"][0]["icon"]
        icon_url = get_icon_url(icon, size=4)

        # Current Weather style (rounded card)
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(180deg, #ffffff 0%, #f3f7ff 100%);
                padding:18px;
                border-radius:14px;
                box-shadow: 0 6px 18px rgba(44,67,88,0.08);
                display: flex;
                align-items: center;
                gap:16px;
                margin-bottom: 18px;
            ">
                <div style="flex:0 0 110px;">
                    <img src="{icon_url}" width="110" />
                </div>
                <div style="flex:1;">
                    <h2 style="margin:0;padding:0;">{city.title()}</h2>
                    <p style="margin:6px 0 0 0;font-size:18px;"><strong>🌡 {temp} °C</strong> &nbsp; • &nbsp; 💧 {humidity}% &nbsp; • &nbsp; 🍃 {wind} m/s</p>
                    <p style="margin:6px 0 0 0;color:#334155;">☁ {cond}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Forecast heading
        st.subheader("📅 5-Day Forecast (12:00 PM entries)")

        forecast = fetch_forecast(city)
        if str(forecast.get("cod")) == "200":
            # Filter forecast list for entries at "12:00:00"
            forecast_list = forecast.get("list", [])
            # Use an ordered set of dates to show up to 5 unique dates
            shown_dates = []
            for item in forecast_list:
                dt_txt = item.get("dt_txt", "")
                # Check for 12:00:00 exactly
                if dt_txt.endswith("12:00:00"):
                    date_str = dt_txt.split(" ")[0]
                    if date_str not in shown_dates:
                        shown_dates.append(date_str)
                        # Build card for this day
                        day_dt = datetime.strptime(date_str, "%Y-%m-%d")
                        day_label = day_dt.strftime("%A, %d %b %Y")
                        day_temp = item["main"].get("temp_max", item["main"].get("temp"))
                        night_temp = item["main"].get("temp_min", item["main"].get("temp"))
                        cond = item["weather"][0]["description"].title()
                        icon = item["weather"][0]["icon"]
                        icon_url = get_icon_url(icon, size=2)

                        # Determine pastel background color by main condition
                        main_cond = item["weather"][0].get("main", "").lower()
                        if "cloud" in main_cond:
                            bg = "#f1f5f9"  # soft grey
                        elif "rain" in main_cond or "drizzle" in main_cond or "thunder" in main_cond:
                            bg = "#eef8ff"  # light blue
                        elif "snow" in main_cond:
                            bg = "#f0fbff"  # very light cyan
                        elif "clear" in main_cond:
                            bg = "#fffaf0"  # light warm
                        else:
                            bg = "#ffffff"  # default

                        # Card markup (vertical stacking)
                        st.markdown(
                            f"""
                            <div style="
                                background: {bg};
                                padding:12px;
                                margin:10px 0;
                                border-radius:12px;
                                border:1px solid rgba(15, 23, 42, 0.04);
                                box-shadow: 0 6px 18px rgba(44,67,88,0.06);
                                display:flex;
                                gap:12px;
                                align-items:center;
                            ">
                                <div style="flex:0 0 64px;">
                                    <img src="{icon_url}" width="64" />
                                </div>
                                <div style="flex:1;">
                                    <div style="font-weight:600;font-size:16px;margin-bottom:4px;">{day_label}</div>
                                    <div style="color:#475569;">☀ Day: <strong>{day_temp}°C</strong> &nbsp; • &nbsp; 🌙 Night: <strong>{night_temp}°C</strong></div>
                                    <div style="color:#64748b;margin-top:6px;">☁ {cond}</div>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        # Stop after 5 days
                        if len(shown_dates) >= 5:
                            break

            if not shown_dates:
                st.info("No 12:00 PM forecast entries available for this location. Showing available forecast points instead.")
                # Fallback: show first up to 5 entries
                count = 0
                for item in forecast_list:
                    if count >= 5:
                        break
                    dt = datetime.fromtimestamp(item.get("dt"))
                    date_label = dt.strftime("%A, %d %b %I:%M %p")
                    temp = item["main"].get("temp")
                    cond = item["weather"][0]["description"].title()
                    icon = item["weather"][0]["icon"]
                    icon_url = get_icon_url(icon, size=2)
                    st.markdown(
                        f"""
                        <div style="
                            background:#f7f9fc;
                            padding:10px;margin:8px 0;border-radius:10px;border:1px solid #e6eef8;
                        ">
                            <img src="{icon_url}" width="44" style="vertical-align:middle;"> <strong>{date_label}</strong><br>
                            🌡 {temp}°C • {cond}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    count += 1

        else:
            st.error("⚠ Failed to load forecast. Try again later.")

    else:
        # Show error message from API if possible
        message = current.get("message", "City not found.")
        st.error(f"❌ {message}")
else:
    st.info("Enter a city to see weather (or leave blank to auto-detect).")

# ---------------------------
# Footer
# ---------------------------
st.markdown(
    """
    <hr style="margin-top:24px;">
    <p style='text-align:center;font-size:14px;color:#475569;'>
    Made with ❤ using Python & Streamlit by <b>Simran Uchagaokar</b>
    </p>
    """,
    unsafe_allow_html=True
)
