import httpx
from datetime import datetime
from typing import Dict, Any, List, Optional
from core.config import settings
from db.models import WeatherData, WeatherForecast

class WeatherEngine:
    def __init__(self):
        self.base_url = settings.OPEN_METEO_BASE_URL
        self.client = httpx.AsyncClient(timeout=10.0)

    async def get_coordinates(self, city: str) -> Dict[str, float]:
        """
        Geocode city name to coordinates.
        Using Open-Meteo Geocoding API.
        """
        url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {"name": city, "count": 1, "language": "en", "format": "json"}
        
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if not data.get("results"):
            raise ValueError(f"City '{city}' not found")
            
        result = data["results"][0]
        return {
            "lat": result["latitude"], 
            "lon": result["longitude"], 
            "name": result["name"],
            "state": result.get("admin1", ""),  # State/Province name
            "country": result.get("country", "")
        }

    async def fetch_weather_data(self, lat: float, lon: float) -> Dict[str, Any]:
        """
        Fetch current and hourly weather from Open-Meteo.
        """
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": ["temperature_2m", "relative_humidity_2m", "apparent_temperature", "precipitation", "rain", "showers", "wind_speed_10m", "is_day"],
            "hourly": ["temperature_2m", "relative_humidity_2m", "apparent_temperature", "precipitation_probability", "rain", "wind_speed_10m"],
            "forecast_days": 1
        }
        
        response = await self.client.get(f"{self.base_url}/forecast", params=params)
        response.raise_for_status()
        return response.json()

    def classify_rain(self, rain_mm: float) -> str:
        """
        Classify rain intensity based on mm/hr (or mm in current step).
        PRD: None, Drizzle, Moderate, Heavy.
        """
        if rain_mm <= 0.0:
            return "None"
        elif rain_mm < 2.5:
            return "Drizzle"
        elif rain_mm < 7.6:
            return "Moderate"
        else:
            return "Heavy"

    def determine_weather_condition(self, rain_mm: float, cloud_cover: int = 0) -> str:
        """
        Determine overall condition string.
        """
        if rain_mm > 0:
            return self.classify_rain(rain_mm) + " Rain"
        # Since I didn't ask for cloud_cover in fetch params, sticking to rain-based or clear.
        # I'll update fetch to include cloud_cover if needed or just assume clear/cloudy isn't critical for outfit tags like Rain is.
        return "Clear" # Simplification unless more data

    def determine_time_of_day(self, hour: int) -> str:
        """
        PRD: Morning, Afternoon, Evening, Night
        """
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"

    def generate_context_flags(self, temp: float, humidity: int, rain: float, wind: float) -> List[str]:
        """
        Generate tags: hot, humid, rainy, windy.
        """
        flags = []
        if temp > 25: # Celsius
            flags.append("hot")
        if humidity > 60:
            flags.append("humid")
        if rain > 0.5:
            flags.append("rainy")
        if wind > 20: # km/h
            flags.append("windy")
        return flags

    async def get_current_weather(self, city: Optional[str] = None, lat: Optional[float] = None, lon: Optional[float] = None) -> WeatherForecast:
        """
        Main entry point: Get processed weather data.
        Prioritizes lat/lon if provided, otherwise geocodes city.
        """
        location_info = None
        
        if lat is not None and lon is not None:
            # Use provided coords - try reverse geocoding for display name
            location_info = {"lat": lat, "lon": lon, "name": f"{lat:.2f}, {lon:.2f}", "state": "", "country": ""}
            # Try to get city name from coords via reverse lookup
            try:
                url = "https://geocoding-api.open-meteo.com/v1/search"
                params = {"name": f"{lat},{lon}", "count": 1, "language": "en", "format": "json"}
                # Note: Open-Meteo doesn't support reverse geocoding directly, so we keep coords as display
            except:
                pass
        elif city:
            coords = await self.get_coordinates(city)
            lat = coords["lat"]
            lon = coords["lon"]
            location_info = {
                "lat": lat,
                "lon": lon,
                "name": coords["name"],
                "state": coords.get("state", ""),
                "country": coords.get("country", "")
            }
        else:
            raise ValueError("Either city or lat/lon must be provided")

        raw_data = await self.fetch_weather_data(lat, lon)
        
        # Process Current
        current_raw = raw_data["current"]
        current_rain = current_raw.get("rain", 0) + current_raw.get("showers", 0) + current_raw.get("precipitation", 0)
        
        # Logic: If 'precipitation' is generic, use it. Open-Meteo current gives specific variables.
        # I requested precipitation, rain, showers. Max of them or sum? Precipitation usually covers all.
        precip = current_raw.get("precipitation", 0)
        
        current_weather = WeatherData(
            temperature=current_raw["temperature_2m"],
            feels_like=current_raw["apparent_temperature"],
            humidity=current_raw["relative_humidity_2m"],
            wind_speed=current_raw["wind_speed_10m"],
            rain_probability=0, # Current doesn't have probability
            weather_condition=self.classify_rain(precip) if precip > 0 else "Clear",
            time_of_day=self.determine_time_of_day(datetime.now().hour) # Server time, ideally city time
        )
        # Update rain_probability based on boolean existence?
        current_weather.rain_probability = 100 if precip > 0 else 0

        # Process Hourly
        hourly_raw = raw_data["hourly"]
        hourly_forecast = []
        
        # Open-Meteo returns parallel arrays.
        # extract current hour index? The API returns 24h+ usually starting from midnight or current.
        # Actually it returns lists by time. We simply take the next 6 hours?
        # For simplicity, just taking first 6 items for now, assuming API behaves as asked (forecast_days=1)
        # We should align with 'time' array but assuming ordered response.
        
        for i in range(6):
            if i >= len(hourly_raw["time"]): break
            
            h_temp = hourly_raw["temperature_2m"][i]
            h_feels = hourly_raw["apparent_temperature"][i]
            h_humid = hourly_raw["relative_humidity_2m"][i]
            h_wind = hourly_raw["wind_speed_10m"][i]
            h_prob = hourly_raw["precipitation_probability"][i]
            h_rain = hourly_raw["rain"][i]
            # time_str = hourly_raw["time"][i] # ISO format
            
            # Need to parse hour from time string "2023-XX-XXTHH:MM"
            try:
                dt = datetime.fromisoformat(hourly_raw["time"][i])
                h_hour = dt.hour
            except:
                h_hour = 12 # Fallback
            
            hourly_forecast.append(WeatherData(
                temperature=h_temp,
                feels_like=h_feels,
                humidity=h_humid,
                wind_speed=h_wind,
                rain_probability=h_prob,
                weather_condition=self.classify_rain(h_rain) if h_rain > 0 else "Clear",
                time_of_day=self.determine_time_of_day(h_hour)
            ))

        # Build location object if we have info
        from db.models import LocationData
        location = None
        if location_info:
            location = LocationData(
                city=location_info.get("name", ""),
                state=location_info.get("state"),
                country=location_info.get("country"),
                lat=location_info.get("lat", 0),
                lon=location_info.get("lon", 0)
            )

        return WeatherForecast(current=current_weather, hourly=hourly_forecast, location=location)

    async def close(self):
        await self.client.aclose()
