from supabase import create_client, Client
from core.config import settings

class SupabaseClient:
    _instance: Client = None
    
    @classmethod
    def get_client(cls) -> Client:
        if cls._instance is None:
            key = settings.SUPABASE_SERVICE_ROLE_KEY
            if not key:
                # Fallback or Stub - Using Anon Key for read-only if feasible, 
                # or just proceeding knowing writes will fail. 
                # Ideally, we should warn. For now, we assume strict backend mode requires it,
                # but to prevent crash we can initialize with a placeholder or skipping.
                # However, supabase-py requires a key.
                # Let's check if we can use a dummy key or raise error ONLY when used.
                print("CRITICAL CHECK: Initializing Supabase with MISSING Service Role Key.")
                key = "MISSING_KEY_STUB" 
            
            cls._instance = create_client(
                settings.SUPABASE_URL,
                key
            )
        return cls._instance

def get_supabase() -> Client:
    """Dependency to get Supabase client"""
    return SupabaseClient.get_client()
