from fastapi import APIRouter, Depends
from app.modules.users.dependencies import require_role
from .service import check_overdue
router=APIRouter(prefix="/api/sla",tags=["sla"])
@router.post("/check")
async def check(user=Depends(require_role("admin"))):
    return {"newly_breached":await check_overdue()}
