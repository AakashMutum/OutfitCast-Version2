from typing import List
from db.models import WeatherData, OutfitData

class ExplanationEngine:
    def generate_explanation(self, outfit: OutfitData, weather: WeatherData) -> str:
        """
        Generate a 'Why this outfit' explanation with highlighted keywords.
        """
        reasons = []
        
        # 1. Weather Context
        if weather.feels_like > 30:
            reasons.append("It's **extremely hot** out, so we chose **light, breathable fabrics** to keep you cool.")
        elif weather.feels_like < 15:
            reasons.append("The temperature is dropping, so **warm layers** are essential.")
            
        if weather.humidity > 60:
            reasons.append("High **humidity** makes it feel warmer; **loose fits** will help with airflow.")
            
        if weather.rain_probability > 30:
            reasons.append("With **rain likely**, we've included **waterproof gear** to keep you dry.")
        elif weather.wind_speed > 20:
             reasons.append("Strong **winds** call for a **windbreaker** or structured outer layer.")
             
        # 2. Outfit Specifics
        if outfit.outerwear:
             reasons.append(f"The **{outfit.outerwear.name}** provides the perfect shield given the conditions.")
             
        # Combine
        if not reasons:
            return "This outfit is balanced for the current mild conditions."
            
        return " ".join(reasons)
