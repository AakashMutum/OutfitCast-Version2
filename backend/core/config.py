import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_ROLE_KEY: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    OPEN_METEO_BASE_URL: str = os.getenv("OPEN_METEO_BASE_URL", "https://api.open-meteo.com/v1")
    
    def __init__(self):
        if not self.SUPABASE_URL:
            raise ValueError("Missing required SUPABASE_URL")
        
        if not self.SUPABASE_SERVICE_ROLE_KEY:
            print("WARNING: SUPABASE_SERVICE_ROLE_KEY is missing. Backend running in restricted mode.")

settings = Settings()
