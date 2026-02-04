from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

# User Profile Models
class UserPreferences(BaseModel):
    comfort_style_ratio: float = Field(default=0.5, ge=0, le=1)
    heat_tolerance: int = Field(default=5, ge=1, le=10)
    sweat_sensitivity: int = Field(default=5, ge=1, le=10)
    preferred_occasions: List[str] = Field(default_factory=list)

class UserProfileCreate(UserPreferences):
    pass

class UserProfileUpdate(BaseModel):
    comfort_style_ratio: Optional[float] = Field(None, ge=0, le=1)
    heat_tolerance: Optional[int] = Field(None, ge=1, le=10)
    sweat_sensitivity: Optional[int] = Field(None, ge=1, le=10)
    preferred_occasions: Optional[List[str]] = None

class UserProfile(UserPreferences):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Wardrobe Item Models
class WardrobeItemCreate(BaseModel):
    category: str = Field(..., pattern="^(tops|bottoms|outerwear|footwear|accessories)$")
    name: str = Field(..., min_length=1, max_length=100)
    fabric: Optional[str] = None
    fit: Optional[str] = Field(None, pattern="^(loose|regular|fitted)$")
    waterproof: bool = False

class WardrobeItem(WardrobeItemCreate):
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

# Weather Models
class WeatherData(BaseModel):
    temperature: float
    feels_like: float
    humidity: int = Field(..., ge=0, le=100)
    wind_speed: float = Field(..., ge=0)
    rain_probability: int = Field(..., ge=0, le=100)
    weather_condition: str
    time_of_day: str = Field(..., pattern="^(morning|afternoon|evening|night)$")

class WeatherForecast(BaseModel):
    current: WeatherData
    hourly: List[WeatherData]
    location: Optional["LocationData"] = None

class LocationData(BaseModel):
    city: str
    state: Optional[str] = None
    country: Optional[str] = None
    lat: float
    lon: float

# Outfit Models
class OutfitComponent(BaseModel):
    category: str
    name: str
    fabric: Optional[str] = None
    fit: Optional[str] = None
    waterproof: bool = False

class OutfitData(BaseModel):
    top: OutfitComponent
    bottom: OutfitComponent
    outerwear: Optional[OutfitComponent] = None
    footwear: OutfitComponent
    accessories: List[OutfitComponent] = Field(default_factory=list)

class OutfitScores(BaseModel):
    comfort_score: float = Field(..., ge=0, le=100)
    style_score: float = Field(..., ge=0, le=100)
    weather_score: float = Field(..., ge=0, le=100)
    final_score: float = Field(..., ge=0, le=100)

class OutfitRecommendation(BaseModel):
    outfit_data: OutfitData
    scores: OutfitScores
    explanation: str
    weather_snapshot: Dict[str, Any]

class OutfitRecommendationCreate(BaseModel):
    user_id: UUID
    weather_snapshot: Dict[str, Any]
    outfit_data: Dict[str, Any]
    comfort_score: float = Field(..., ge=0, le=100)
    style_score: float = Field(..., ge=0, le=100)
    weather_score: float = Field(..., ge=0, le=100)

class OutfitRecommendationResponse(OutfitRecommendationCreate):
    id: str  # Changed from UUID to str for flexibility
    created_at: str  # Changed from datetime to str for flexibility
    explanation: str
    scores: Optional[OutfitScores] = None
    location: Optional[LocationData] = None  # Add location data

    class Config:
        from_attributes = True

# Recommendation Request
class RecommendationRequest(BaseModel):
    city: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    time_of_day: str = Field(..., pattern="^(morning|afternoon|evening|night)$")
    occasion: Optional[str] = None

# Feedback Models
class FeedbackCreate(BaseModel):
    outfit_id: UUID
    rating: int = Field(..., ge=-1, le=1)
    
    @field_validator('rating')
    @classmethod
    def validate_rating(cls, v):
        if v not in [-1, 1]:
            raise ValueError('Rating must be -1 (dislike) or 1 (like)')
        return v

class Feedback(FeedbackCreate):
    id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

# Response Models
class SuccessResponse(BaseModel):
    message: str
    data: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
