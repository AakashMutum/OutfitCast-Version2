from typing import List, Dict, Any, Optional
from db.models import OutfitComponent, UserPreferences, WeatherData

# Static Knowledge Base of Generic Items
GENERIC_ITEMS = {
    "tops": [
        {"name": "Cotton T-Shirt", "fabric": "cotton", "fit": "regular", "warmth": 1},
        {"name": "Linen Shirt", "fabric": "linen", "fit": "loose", "warmth": 1},
        {"name": "Polo Shirt", "fabric": "cotton", "fit": "regular", "warmth": 2},
        {"name": "Light Hoodie", "fabric": "cotton_blend", "fit": "regular", "warmth": 3},
        {"name": "Wool Sweater", "fabric": "wool", "fit": "regular", "warmth": 4},
        {"name": "Thermal Top", "fabric": "synthetic", "fit": "fitted", "warmth": 5},
    ],
    "bottoms": [
        {"name": "Cotton Shorts", "fabric": "cotton", "fit": "regular", "warmth": 1},
        {"name": "Linen Trousers", "fabric": "linen", "fit": "loose", "warmth": 2},
        {"name": "Chinos", "fabric": "cotton", "fit": "regular", "warmth": 3},
        {"name": "Jeans", "fabric": "denim", "fit": "regular", "warmth": 3},
        {"name": "Wool Trousers", "fabric": "wool", "fit": "regular", "warmth": 4},
    ],
    "outerwear": [
        {"name": "Denim Jacket", "fabric": "denim", "fit": "regular", "warmth": 2, "waterproof": False},
        {"name": "Windbreaker", "fabric": "nylon", "fit": "loose", "warmth": 2, "waterproof": True},
        {"name": "Raincoat", "fabric": "synthetic", "fit": "loose", "warmth": 2, "waterproof": True},
        {"name": "Puffer Jacket", "fabric": "down", "fit": "regular", "warmth": 5, "waterproof": True},
        {"name": "Wool Coat", "fabric": "wool", "fit": "regular", "warmth": 4, "waterproof": False},
    ],
    "footwear": [
        {"name": "Sandals", "fabric": "leather", "waterproof": False, "warmth": 1},
        {"name": "Canvas Sneakers", "fabric": "canvas", "waterproof": False, "warmth": 2},
        {"name": "Leather Sneakers", "fabric": "leather", "waterproof": False, "warmth": 2},
        {"name": "Rain Boots", "fabric": "rubber", "waterproof": True, "warmth": 3},
        {"name": "Leather Boots", "fabric": "leather", "waterproof": False, "warmth": 4},
    ],
    "accessories": [
        {"name": "Sunglasses", "category": "eyewear"},
        {"name": "Cap", "category": "headwear"},
        {"name": "Beanie", "category": "headwear", "warmth": 3},
        {"name": "Scarf", "category": "neckwear", "warmth": 2},
        {"name": "Umbrella", "category": "gear", "waterproof": True},
    ]
}

class OutfitRuleEngine:
    def __init__(self):
        pass

    def apply_rules(self, weather: WeatherData, prefs: UserPreferences) -> Dict[str, Any]:
        """
        Derive constraints and feature boosts from weather and prefs.
        """
        constraints = {
            "min_warmth": 0,
            "max_warmth": 10,
            "waterproof_required": False,
            "windproof_required": False,
            "preferred_fabrics": [],
            "avoid_fabrics": [],
            "fit_preference": None
        }

        # Temp Rules (Celsius)
        # Using heat_tolerance to adjust thresholds
        # standard hot > 25. If heat_tolerance is high (10), hot > 30?
        # Let's simple logical adjust: effective_temp = temp - (tolerance - 5)
        # standardized tolerance 5.
        
        # 1. Temperature Logic
        if weather.feels_like > 30:
            constraints["max_warmth"] = 1
            constraints["preferred_fabrics"].append("linen")
            constraints["preferred_fabrics"].append("cotton")
            constraints["fit_preference"] = "loose"
        elif weather.feels_like > 25:
            constraints["max_warmth"] = 2
            constraints["fit_preference"] = "loose"
        elif weather.feels_like > 20:
            constraints["min_warmth"] = 1
            constraints["max_warmth"] = 3
        elif weather.feels_like > 15:
            constraints["min_warmth"] = 2
            constraints["max_warmth"] = 4
        elif weather.feels_like > 10:
            constraints["min_warmth"] = 3
            constraints["max_warmth"] = 5
        elif weather.feels_like > 0:
            constraints["min_warmth"] = 4
            constraints["max_warmth"] = 6
        else:
            constraints["min_warmth"] = 5
            constraints["max_warmth"] = 10

        # 2. Humidity Logic
        if weather.humidity > 60:
            constraints["preferred_fabrics"].append("linen")
            constraints["preferred_fabrics"].append("technical_performance")
            constraints["avoid_fabrics"].append("polyester") # heavy synthetics
            if not constraints["fit_preference"]:
                constraints["fit_preference"] = "loose"

        # 3. Rain Logic
        # WeatherData calls it 'rain_probability' but check condition string too
        if weather.rain_probability > 30 or "rain" in weather.weather_condition.lower() or "drizzle" in weather.weather_condition.lower():
            constraints["waterproof_required"] = True
            constraints["avoid_fabrics"].append("suede")
            constraints["avoid_fabrics"].append("silk")
            constraints["avoid_fabrics"].append("canvas") # gets wet easily

        # 4. Wind Logic
        if weather.wind_speed > 20:
            constraints["windproof_required"] = True
            # Prefer layers? logic handled in generation typically by adding outerwear

        return constraints

    def score_item(self, item: Dict[str, Any], constraints: Dict[str, Any]) -> float:
        """
        Score a generic item against constraints. 0.0 to 1.0
        """
        score = 1.0
        
        # Waterproof check (Critical)
        if constraints["waterproof_required"]:
            if item.get("category") in ["outerwear", "footwear", "gear"]:
                if not item.get("waterproof", False):
                    score *= 0.2 # Heavily penalize non-waterproof outer/shoes in rain
                else:
                    score *= 1.5 # Boost waterproof items

        # Warmth check
        item_warmth = item.get("warmth", 2)
        if item_warmth < constraints["min_warmth"]:
            score *= 0.5
        if item_warmth > constraints["max_warmth"]:
            score *= 0.5  # Too warm is bad too

        # Fabric check
        if item.get("fabric") in constraints["preferred_fabrics"]:
            score *= 1.3
        if item.get("fabric") in constraints["avoid_fabrics"]:
            score *= 0.3

        # Fit check
        if constraints["fit_preference"] and item.get("fit") == constraints["fit_preference"]:
            score *= 1.2
            
        return score

    def generate_outfit(self, weather: WeatherData, prefs: UserPreferences) -> Dict[str, Any]:
        """
        Generate a complete outfit recommendation.
        """
        constraints = self.apply_rules(weather, prefs)
        
        outfit = {
            "top": None,
            "bottom": None,
            "outerwear": None,
            "footwear": None,
            "accessories": []
        }
        
        # Select Top
        best_top = max(GENERIC_ITEMS["tops"], key=lambda x: self.score_item(x, constraints))
        outfit["top"] = OutfitComponent(category="tops", **best_top)
        
        # Select Bottom
        best_bottom = max(GENERIC_ITEMS["bottoms"], key=lambda x: self.score_item(x, constraints))
        outfit["bottom"] = OutfitComponent(category="bottoms", **best_bottom)
        
        # Select Footwear
        best_shoes = max(GENERIC_ITEMS["footwear"], key=lambda x: self.score_item(x, constraints))
        outfit["footwear"] = OutfitComponent(category="footwear", **best_shoes)
        
        # Select Outerwear (if needed based on temp or rain/wind)
        needs_outerwear = False
        if constraints["min_warmth"] >= 3:
             needs_outerwear = True
        if constraints["waterproof_required"]:
             needs_outerwear = True
        if constraints["windproof_required"]:
             needs_outerwear = True
             
        if needs_outerwear:
             best_outer = max(GENERIC_ITEMS["outerwear"], key=lambda x: self.score_item(x, constraints))
             outfit["outerwear"] = OutfitComponent(category="outerwear", **best_outer)
             
        # Accessories
        if constraints["waterproof_required"]:
             umbrella = next((i for i in GENERIC_ITEMS["accessories"] if i["name"] == "Umbrella"), None)
             if umbrella:
                 outfit["accessories"].append(OutfitComponent(category="accessories", **umbrella))
                 
        if 8 <= datetime.now().hour <= 17 and "sun" in weather.weather_condition.lower(): # Simple sun check
             sunnies = next((i for i in GENERIC_ITEMS["accessories"] if i["name"] == "Sunglasses"), None)
             if sunnies:
                  outfit["accessories"].append(OutfitComponent(category="accessories", **sunnies))

        return outfit
