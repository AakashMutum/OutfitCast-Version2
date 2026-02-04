from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import weather, recommendations, feedback, users

app = FastAPI(
    title="OutfitCast API",
    description="Weather-aware outfit recommendation API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(weather.router)
app.include_router(recommendations.router)
app.include_router(feedback.router)
app.include_router(users.router)

@app.get("/")
async def root():
    return {"message": "OutfitCast API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
