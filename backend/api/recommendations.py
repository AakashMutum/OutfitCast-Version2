from fastapi import APIRouter, Depends, HTTPException
from db.models import OutfitRecommendationResponse, RecommendationRequest, UserPreferences
from logic.weather_engine import WeatherEngine
from logic.outfit_rules import OutfitRuleEngine
from logic.scoring import ScoringEngine
from logic.explanation_engine import ExplanationEngine
from db.supabase import get_supabase
from supabase import Client
from db.models import OutfitData

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

@router.post("/generate", response_model=OutfitRecommendationResponse)
async def generate_recommendation(
    req: RecommendationRequest,
    supabase: Client = Depends(get_supabase)
):
    """
    Generate an outfit recommendation based on weather and preferences.
    No manual JWT auth - Supabase RLS handles permissions.
    """
    # 1. Use default preferences (RLS will handle user-specific data)
    prefs = UserPreferences()

    # 2. Get Weather
    w_engine = WeatherEngine()
    try:
        weather_forecast = await w_engine.get_current_weather(
            city=req.city, 
            lat=req.lat, 
            lon=req.lon
        )
        weather = weather_forecast.current
        location = weather_forecast.location
    except Exception as e:
        await w_engine.close()
        raise HTTPException(status_code=400, detail=f"Weather error: {str(e)}")
    finally:
        await w_engine.close()

    # 3. Generate Outfit
    rules_engine = OutfitRuleEngine()
    outfit_dict = rules_engine.generate_outfit(weather, prefs)
    outfit_data = OutfitData(**outfit_dict)

    # 4. Score
    scoring = ScoringEngine()
    scores = scoring.calculate_scores(outfit_data, weather, prefs)

    # 5. Explain
    explainer = ExplanationEngine()
    explanation = explainer.generate_explanation(outfit_data, weather)

    # 6. Build response (skip DB save for public endpoint)
    return OutfitRecommendationResponse(
        id="temp-" + str(hash(req.city or f"{req.lat},{req.lon}")),
        user_id="anonymous",
        weather_snapshot=weather.model_dump(),
        outfit_data=outfit_data.model_dump(),
        comfort_score=scores.comfort_score,
        style_score=scores.style_score,
        weather_score=scores.weather_score,
        created_at="",
        explanation=explanation,
        scores=scores,
        location=location
    )
