from fastapi import APIRouter, Depends, HTTPException
from db.models import FeedbackCreate, SuccessResponse
from db.supabase import get_supabase
from supabase import Client

router = APIRouter(prefix="/feedback", tags=["Feedback"])

@router.post("/", response_model=SuccessResponse)
async def submit_feedback(
    feedback: FeedbackCreate,
    supabase: Client = Depends(get_supabase)
):
    """
    Submit feedback for an outfit recommendation.
    No manual JWT auth - Supabase RLS handles permissions.
    """
    try:
        entry = feedback.model_dump()
        supabase.table("feedback").insert(entry).execute()
        return SuccessResponse(message="Feedback submitted successfully")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
