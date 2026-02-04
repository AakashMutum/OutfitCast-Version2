from fastapi import APIRouter, Depends, HTTPException
from logic.weather_engine import WeatherEngine
from db.models import WeatherForecast, ErrorResponse
from typing import Dict, Any
from typing import Dict, Any, Optional

router = APIRouter(prefix="/weather", tags=["Weather"])

@router.get("/current", response_model=WeatherForecast)
async def get_weather(city: Optional[str] = None, lat: Optional[float] = None, lon: Optional[float] = None):
    w_engine = WeatherEngine()
    try:
        data = await w_engine.get_current_weather(city=city, lat=lat, lon=lon)
        return data
    except ValueError as val_err:
        raise HTTPException(status_code=400, detail=str(val_err))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await w_engine.close()
