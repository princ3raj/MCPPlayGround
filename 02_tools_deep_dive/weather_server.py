"""
Lesson 2: Weather Server - Async Tools & Context
=================================================

This server demonstrates:
1. Async tool functions
2. Using Context for logging and progress
3. More complex data structures
4. Default parameters

Run with:
    python weather_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

import asyncio
from typing import Optional
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession

# Create the server
mcp = FastMCP("Weather Service")


# ============================================================
# Data Models (Pydantic for structured output)
# ============================================================

class WeatherData(BaseModel):
    """Structured weather data response"""
    city: str
    country: str
    temperature: float
    unit: str
    condition: str
    humidity: int
    wind_speed: float
    wind_unit: str


class ForecastDay(BaseModel):
    """Single day forecast"""
    day: str
    high: float
    low: float
    condition: str


class Forecast(BaseModel):
    """Multi-day forecast response"""
    city: str
    days: list[ForecastDay]


# ============================================================
# Mock Weather Data (In real app, this would call an API)
# ============================================================

MOCK_WEATHER = {
    "london": {"temp_c": 12, "condition": "Cloudy", "humidity": 80, "wind_kmh": 15},
    "new york": {"temp_c": 18, "condition": "Sunny", "humidity": 55, "wind_kmh": 10},
    "tokyo": {"temp_c": 22, "condition": "Partly Cloudy", "humidity": 65, "wind_kmh": 8},
    "sydney": {"temp_c": 28, "condition": "Sunny", "humidity": 45, "wind_kmh": 20},
    "mumbai": {"temp_c": 32, "condition": "Hot", "humidity": 70, "wind_kmh": 12},
    "paris": {"temp_c": 15, "condition": "Rainy", "humidity": 85, "wind_kmh": 18},
}


# ============================================================
# Simple Weather Tool
# ============================================================

@mcp.tool()
def get_weather(city: str, unit: str = "celsius") -> WeatherData:
    """
    Get current weather for a city.
    
    Args:
        city: Name of the city (e.g., "London", "New York")
        unit: Temperature unit - "celsius" or "fahrenheit" (default: celsius)
        
    Returns:
        Current weather data for the city
    """
    city_lower = city.lower()
    
    if city_lower not in MOCK_WEATHER:
        # Return a default/unknown response
        return WeatherData(
            city=city,
            country="Unknown",
            temperature=20.0,
            unit=unit,
            condition="Data unavailable",
            humidity=50,
            wind_speed=10.0,
            wind_unit="km/h"
        )
    
    data = MOCK_WEATHER[city_lower]
    temp = data["temp_c"]
    
    # Convert temperature if needed
    if unit.lower() == "fahrenheit":
        temp = (temp * 9/5) + 32
    
    return WeatherData(
        city=city.title(),
        country="Demo Country",
        temperature=round(temp, 1),
        unit=unit,
        condition=data["condition"],
        humidity=data["humidity"],
        wind_speed=data["wind_kmh"],
        wind_unit="km/h"
    )


# ============================================================
# Async Tool with Context (Progress Reporting)
# ============================================================

@mcp.tool()
async def get_forecast(
    city: str,
    days: int = 5,
    ctx: Context[ServerSession, None] = None
) -> Forecast:
    """
    Get a multi-day weather forecast for a city.
    
    This demonstrates:
    - Async tool function
    - Progress reporting via Context
    - Logging via Context
    
    Args:
        city: Name of the city
        days: Number of days to forecast (1-7, default: 5)
        
    Returns:
        Multi-day forecast data
    """
    # Clamp days to valid range
    days = max(1, min(7, days))
    
    # Log that we're starting (visible in MCP Inspector)
    if ctx:
        await ctx.info(f"Fetching {days}-day forecast for {city}...")
    
    forecast_days = []
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", 
                 "Friday", "Saturday", "Sunday"]
    conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Rainy", "Windy"]
    
    for i in range(days):
        # Report progress
        if ctx:
            await ctx.report_progress(
                progress=i + 1,
                total=days,
                message=f"Fetching day {i + 1}..."
            )
        
        # Simulate API delay
        await asyncio.sleep(0.3)
        
        # Generate mock forecast data
        base_temp = 20 + (i % 5) - 2
        forecast_days.append(ForecastDay(
            day=day_names[i % 7],
            high=base_temp + 5,
            low=base_temp - 3,
            condition=conditions[i % len(conditions)]
        ))
    
    if ctx:
        await ctx.info(f"Forecast complete for {city}!")
    
    return Forecast(city=city.title(), days=forecast_days)


# ============================================================
# Tool that Compares Multiple Cities
# ============================================================

@mcp.tool()
def compare_weather(cities: list[str]) -> dict:
    """
    Compare weather across multiple cities.
    
    Args:
        cities: List of city names to compare
        
    Returns:
        Comparison data including hottest, coldest, and all cities
    """
    if not cities:
        return {"error": "Please provide at least one city"}
    
    results = []
    for city in cities:
        weather = get_weather(city, "celsius")
        results.append({
            "city": weather.city,
            "temperature": weather.temperature,
            "condition": weather.condition
        })
    
    # Sort by temperature
    sorted_results = sorted(results, key=lambda x: x["temperature"], reverse=True)
    
    return {
        "comparison": sorted_results,
        "hottest": sorted_results[0] if sorted_results else None,
        "coldest": sorted_results[-1] if sorted_results else None,
        "average_temp": sum(r["temperature"] for r in results) / len(results)
    }


# ============================================================
# Available Cities Tool
# ============================================================

@mcp.tool()
def list_available_cities() -> list[str]:
    """
    List all cities with available weather data.
    
    Returns:
        List of city names
    """
    return [city.title() for city in MOCK_WEATHER.keys()]


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    print("🌤️  Starting Weather MCP Server...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 50)
    print("Available tools: get_weather, get_forecast, compare_weather, list_available_cities")
    print(f"Available cities: {', '.join(c.title() for c in MOCK_WEATHER.keys())}")
    print("-" * 50)
    
    mcp.run(transport="streamable-http")
