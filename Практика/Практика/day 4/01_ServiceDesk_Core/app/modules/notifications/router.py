from fastapi import APIRouter, Depends
from app.modules.users.dependencies import current_user
from .repository import list_for_user
from .schemas import NotificationRead
router=APIRouter(prefix="/api/notifications",tags=["notifications"])
@router.get("",response_model=list[NotificationRead])
async def mine(user=Depends(current_user)):
    return await list_for_user(user.id)
