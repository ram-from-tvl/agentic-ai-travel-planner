"""
Weather Tools - OpenWeatherMap API Integration

Uses OpenWeatherMap API for weather data.
Free tier: 1000 API calls/day

Get your API key at: https://openweathermap.org/api
"""

import os
import requests
from datetime import datetime
from typing import Optional


def get_api_key() -> Optional[str]:
    """Get OpenWeatherMap API key from environment."""
    return os.getenv("OPENWEATHERMAP_API_KEY")


def get_current_weather(city: str) -> str:
    """
    Get current weather for a city.
    
    Args:
        city: City name (e.g., "Paris", "Tokyo")
        
    Returns:
        Formatted weather information
    """
    api_key = get_api_key()
    
    if not api_key:
        return _mock_current_weather(city)
    
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"  # Celsius
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Extract data
        temp_c = data['main']['temp']
        temp_f = (temp_c * 9/5) + 32
        feels_like_c = data['main']['feels_like']
        feels_like_f = (feels_like_c * 9/5) + 32
        humidity = data['main']['humidity']
        description = data['weather'][0]['description'].title()
        wind_speed = data['wind']['speed']
        
        # Get weather icon/emoji
        icon = _get_weather_emoji(data['weather'][0]['main'])
        
        return f"""
**{icon} Current Weather in {city}:**

🌡️ Temperature: {temp_c:.1f}°C / {temp_f:.1f}°F
🤔 Feels like: {feels_like_c:.1f}°C / {feels_like_f:.1f}°F
☁️ Conditions: {description}
💧 Humidity: {humidity}%
💨 Wind: {wind_speed} m/s

**Packing tip:** {_get_packing_tip(temp_c, description)}
"""
        
    except requests.exceptions.RequestException as e:
        return f"Error fetching weather: {str(e)}"


def get_weather_forecast(city: str, days: int = 5) -> str:
    """
    Get weather forecast for a city.
    
    Args:
        city: City name
        days: Number of days (1-5)
        
    Returns:
        Formatted weather forecast
    """
    api_key = get_api_key()
    
    if not api_key:
        return _mock_weather_forecast(city, days)
    
    try:
        url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        # Group by day (API returns 3-hour intervals)
        daily_forecasts = {}
        for item in data['list']:
            date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
            if date not in daily_forecasts:
                daily_forecasts[date] = {
                    'temps': [],
                    'conditions': [],
                }
            daily_forecasts[date]['temps'].append(item['main']['temp'])
            daily_forecasts[date]['conditions'].append(item['weather'][0]['main'])
        
        # Build forecast
        results = [f"**📅 {days}-Day Forecast for {city}:**\n"]
        
        for i, (date, forecast) in enumerate(list(daily_forecasts.items())[:days]):
            avg_temp = sum(forecast['temps']) / len(forecast['temps'])
            min_temp = min(forecast['temps'])
            max_temp = max(forecast['temps'])
            
            # Most common condition
            condition = max(set(forecast['conditions']), key=forecast['conditions'].count)
            icon = _get_weather_emoji(condition)
            
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            day_name = date_obj.strftime('%A')
            
            results.append(f"""
**{day_name} ({date})** {icon}
   🌡️ {min_temp:.0f}°C - {max_temp:.0f}°C
   ☁️ {condition}
""")
        
        return "\n".join(results)
        
    except requests.exceptions.RequestException as e:
        return f"Error fetching forecast: {str(e)}"


def _get_weather_emoji(condition: str) -> str:
    """Get emoji for weather condition."""
    condition_map = {
        'Clear': '☀️',
        'Clouds': '☁️',
        'Rain': '🌧️',
        'Drizzle': '🌦️',
        'Thunderstorm': '⛈️',
        'Snow': '❄️',
        'Mist': '🌫️',
        'Fog': '🌫️',
    }
    return condition_map.get(condition, '🌤️')


def _get_packing_tip(temp: float, condition: str) -> str:
    """Get packing tip based on weather."""
    tips = []
    
    if temp > 25:
        tips.append("Pack light, breathable clothing and sunscreen")
    elif temp > 15:
        tips.append("Bring layers - light jacket for evenings")
    elif temp > 5:
        tips.append("Pack warm layers and a good jacket")
    else:
        tips.append("Bundle up! Bring warm coat, gloves, and scarf")
    
    condition_lower = condition.lower()
    if 'rain' in condition_lower or 'drizzle' in condition_lower:
        tips.append("Don't forget an umbrella and waterproof jacket!")
    elif 'snow' in condition_lower:
        tips.append("Waterproof boots recommended")
    
    return " ".join(tips)


# ===========================================
# Mock Functions (for testing without API key)
# ===========================================

def _mock_current_weather(city: str) -> str:
    """Mock current weather for testing."""
    return f"""
**[Mock] ☀️ Current Weather in {city}:**

🌡️ Temperature: 22°C / 72°F
🤔 Feels like: 24°C / 75°F
☁️ Conditions: Partly Cloudy
💧 Humidity: 45%
💨 Wind: 3.5 m/s

**Packing tip:** Bring layers - light jacket for evenings

💡 *This is mock data. Add OPENWEATHERMAP_API_KEY to .env for real weather.*
"""


def _mock_weather_forecast(city: str, days: int) -> str:
    """Mock weather forecast for testing."""
    forecast_days = [
        ("Monday", "22°C - 28°C", "☀️ Clear"),
        ("Tuesday", "20°C - 26°C", "🌤️ Partly Cloudy"),
        ("Wednesday", "18°C - 24°C", "🌧️ Light Rain"),
        ("Thursday", "19°C - 25°C", "☁️ Cloudy"),
        ("Friday", "21°C - 27°C", "☀️ Sunny"),
    ]
    
    results = [f"**[Mock] 📅 {days}-Day Forecast for {city}:**\n"]
    
    for day, temp, condition in forecast_days[:days]:
        results.append(f"""
**{day}** {condition.split()[0]}
   🌡️ {temp}
   ☁️ {condition.split(maxsplit=1)[1] if len(condition.split()) > 1 else condition}
""")
    
    results.append("\n💡 *This is mock data. Add OPENWEATHERMAP_API_KEY to .env for real forecasts.*")
    
    return "\n".join(results)
