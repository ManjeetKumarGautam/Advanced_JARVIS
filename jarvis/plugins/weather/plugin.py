"""
JARVIS Weather Plugin — Real-time weather information.

Uses the Open-Meteo API (free, no API key required).
"""

from __future__ import annotations

from typing import Any

import httpx
from loguru import logger

from jarvis.plugins.base import BasePlugin, PluginMetadata
from jarvis.services.ai.function_registry import function_registry


class WeatherPlugin(BasePlugin):
    """Weather information plugin using Open-Meteo API."""

    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="weather",
            version="1.0.0",
            description="Real-time weather information using Open-Meteo API",
            author="JARVIS Team",
            category="productivity",
        )

    async def activate(self) -> None:
        """Register weather functions for AI tool calling."""

        @function_registry.register(
            name="get_weather",
            description="Get current weather for a city. Returns temperature, conditions, humidity, and wind speed.",
            parameters={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g., 'London', 'New York', 'Mumbai')",
                    }
                },
                "required": ["city"],
            },
            category="weather",
        )
        async def get_weather(city: str) -> dict:
            return await self._get_weather(city)

        logger.info("Weather plugin activated")

    async def deactivate(self) -> None:
        """Clean up weather plugin."""
        logger.info("Weather plugin deactivated")

    async def _get_weather(self, city: str) -> dict[str, Any]:
        """Fetch weather data for a city.

        Uses Open-Meteo geocoding + weather API (free, no key needed).
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Step 1: Geocode the city name
                geo_response = await client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": city, "count": 1, "language": "en"},
                )
                geo_data = geo_response.json()

                if not geo_data.get("results"):
                    return {"status": "error", "message": f"City '{city}' not found"}

                location = geo_data["results"][0]
                lat = location["latitude"]
                lon = location["longitude"]
                city_name = location["name"]
                country = location.get("country", "")

                # Step 2: Get weather data
                weather_response = await client.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,is_day",
                        "temperature_unit": "celsius",
                        "wind_speed_unit": "kmh",
                    },
                )
                weather_data = weather_response.json()
                current = weather_data["current"]

                # Map weather codes to descriptions
                weather_desc = self._weather_code_to_description(
                    current["weather_code"]
                )

                return {
                    "status": "success",
                    "city": city_name,
                    "country": country,
                    "temperature_c": current["temperature_2m"],
                    "feels_like_c": current["apparent_temperature"],
                    "humidity_percent": current["relative_humidity_2m"],
                    "wind_speed_kmh": current["wind_speed_10m"],
                    "conditions": weather_desc,
                    "is_day": bool(current["is_day"]),
                    "message": (
                        f"Weather in {city_name}, {country}: {weather_desc}, "
                        f"{current['temperature_2m']}°C (feels like {current['apparent_temperature']}°C), "
                        f"humidity {current['relative_humidity_2m']}%, "
                        f"wind {current['wind_speed_10m']} km/h"
                    ),
                }

        except httpx.TimeoutException:
            return {"status": "error", "message": "Weather service timed out"}
        except Exception as e:
            logger.error("Weather API error: {}", str(e))
            return {"status": "error", "message": f"Weather lookup failed: {str(e)}"}

    @staticmethod
    def _weather_code_to_description(code: int) -> str:
        """Convert WMO weather code to human-readable description."""
        codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            80: "Slight rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Slight snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail",
        }
        return codes.get(code, "Unknown")
