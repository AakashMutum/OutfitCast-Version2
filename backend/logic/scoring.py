from db.models import OutfitData, OutfitScores, UserPreferences, WeatherData

class ScoringEngine:
    def calculate_scores(self, outfit: OutfitData, weather: WeatherData, prefs: UserPreferences) -> OutfitScores:
        """
        Calculate Comfort, Style, and Weather Suitability scores.
        """
        
        # 1. Weather Suitability Score (0-100)
        # Based on how well items match constraints derived from weather
        # We can reuse logic from outfit_rules essentially, or re-evaluate attributes.
        # For simplicity, I will implement specific checks here.
        
        weather_score = 100.0
        
        # Temp check (Warmth mismatch)
        total_warmth = self._estimate_outfit_warmth(outfit)
        target_warmth = self._get_target_warmth(weather.feels_like)
        diff = abs(total_warmth - target_warmth)
        weather_score -= (diff * 10) # Penalize 10 points per warmth unit off
        
        # Rain check
        if weather.rain_probability > 30:
            has_waterproof = False
            if outfit.outerwear and getattr(outfit.outerwear, 'waterproof', False):
                has_waterproof = True
            if outfit.footwear and getattr(outfit.footwear, 'waterproof', False):
                has_waterproof = True # Partial credit or full?
            
            # Accessories check for umbrella
            for acc in outfit.accessories:
                if acc.name == "Umbrella":
                    has_waterproof = True
            
            if not has_waterproof:
                weather_score -= 40 # Heavy penalty for getting wet
                
        # Clamp
        weather_score = max(0.0, min(100.0, weather_score))
        
        # 2. Comfort Score (0-100)
        # Base determined by Fabric + Fit + User Sensitivity
        comfort_score = 80.0 # Start high
        
        # Humidity penalty
        if weather.humidity > 60:
            for item in [outfit.top, outfit.bottom]:
                if item and item.fabric in ["polyester", "synthetic"]:
                    comfort_score -= 15
                if item and item.fabric in ["linen", "cotton"]:
                    comfort_score += 5
                    
        # Sweat Sensitivity penalty
        if prefs.sweat_sensitivity > 5 and weather.feels_like > 25:
             # User hates sweating.
             if outfit.top.fit == "fitted":
                 comfort_score -= 10
        
        comfort_score = max(0.0, min(100.0, comfort_score))
        
        # 3. Style Score (0-100)
        # Subjective/Static for now, or matching Occasion.
        # Rule of thumb: Higher layer usage = more style? Color matching?
        # For MVP, we base it on item "tier" or random variation plus consistency.
        style_score = 85.0 
        
        # Occasion matching (if we had occasion data in OutfitData or Request)
        # For now, simplistic.
        if outfit.outerwear: # Layering adds style usually
            style_score += 5
            
        style_score = max(0.0, min(100.0, style_score))
        
        # 4. Final Weighted Score
        # Comfort vs Style ratio (0.0 = all comfort, 1.0 = all style)
        # Default 0.5
        ratio = prefs.comfort_style_ratio
        
        # Weighted average of Comfort and Style, then multiplied by Weather Suitability factor?
        # Or simple weighted sum of all three. 
        # Weather score is critical. If weather score is low, final should be low.
        
        base_mix = (style_score * ratio) + (comfort_score * (1 - ratio))
        
        # Weather score acts as a multiplier or heavy weight?
        # Let's say Final = (BaseMix * 0.4) + (Weather * 0.6) -> Weather is dominant.
        final_score = (base_mix * 0.4) + (weather_score * 0.6)
        
        return OutfitScores(
            comfort_score=round(comfort_score, 1),
            style_score=round(style_score, 1),
            weather_score=round(weather_score, 1),
            final_score=round(final_score, 1)
        )

    def _estimate_outfit_warmth(self, outfit: OutfitData) -> int:
        # Sum warmth of items. 
        # We need warmth metadata. Since OutfitComponent doesn't have 'warmth' field in models.py explicitly defined in schema?
        # Wait, models.py OutfitComponent has category, name, fabric, fit, waterproof. NO warmth.
        # I should have added warmth to models or I need to lookup 'name' in GENERIC_ITEMS to get warmth.
        # Lookup helper:
        w = 0
        from logic.outfit_rules import GENERIC_ITEMS
        
        def get_w(cat, name):
            # Flatten generic items list
            items = GENERIC_ITEMS.get(cat, [])
            for i in items:
                if i["name"] == name:
                    return i.get("warmth", 0)
            return 0
            
        w += get_w("tops", outfit.top.name)
        w += get_w("bottoms", outfit.bottom.name)
        if outfit.outerwear:
            w += get_w("outerwear", outfit.outerwear.name)
            
        return w

    def _get_target_warmth(self, temp: float) -> int:
        # Map temp to needed warmth roughly
        if temp > 30: return 2
        if temp > 25: return 3
        if temp > 20: return 4 # 1 top + 1 bottom = 1+1 = 2... wait warmth scale in generic items.
        # T-Shirt(1) + Shorts(1) = 2.
        # Sweater(4) + Jeans(3) = 7.
        # Logic:
        # > 30C: 2
        # 20-30C: 3-4
        # 15-20C: 5-6
        # 10-15C: 7-8
        # < 10C: 9+
        if temp > 30: return 2
        if temp > 25: return 3
        if temp > 20: return 4
        if temp > 15: return 6
        if temp > 10: return 8
        return 10
