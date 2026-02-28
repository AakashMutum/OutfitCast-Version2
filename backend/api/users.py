from fastapi import APIRouter, Depends, HTTPException
from db.models import UserProfile, UserProfileUpdate, WardrobeItem, WardrobeItemCreate, SuccessResponse
from db.supabase import get_supabase
from supabase import Client
from typing import List

router = APIRouter(prefix="/users", tags=["Users"])

# Preferences Endpoints
@router.get("/preferences", response_model=UserProfile)
async def get_preferences(
    supabase: Client = Depends(get_supabase)
):
    # Without auth, return default preferences
    # In production with RLS, Supabase handles user filtering
    return UserProfile()

@router.put("/preferences", response_model=UserProfile)
async def update_preferences(
    prefs: UserProfileUpdate,
    supabase: Client = Depends(get_supabase)
):
    updates = {k: v for k, v in prefs.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Return updated prefs (in production, RLS handles user context)
    return UserProfile(**updates)

# Wardrobe Endpoints
@router.get("/wardrobe", response_model=List[WardrobeItem])
async def get_wardrobe(
    supabase: Client = Depends(get_supabase)
):
    # Return empty wardrobe for now (RLS will filter by user)
    res = supabase.table("wardrobe_items").select("*").execute()
    return res.data if res.data else []

@router.post("/wardrobe", response_model=WardrobeItem)
async def add_wardrobe_item(
    item: WardrobeItemCreate,
    supabase: Client = Depends(get_supabase)
):
    data = item.model_dump()
    # Note: In production with RLS, user_id is handled by Supabase
    res = supabase.table("wardrobe_items").insert(data).execute()
    if res.data:
        return res.data[0]
    raise HTTPException(status_code=500, detail="Failed to add item")

@router.delete("/wardrobe/{item_id}", response_model=SuccessResponse)
async def delete_wardrobe_item(
    item_id: str,
    supabase: Client = Depends(get_supabase)
):
    res = supabase.table("wardrobe_items").delete().eq("id", item_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Item not found")
    return SuccessResponse(message="Item deleted")
