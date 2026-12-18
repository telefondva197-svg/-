from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.dependencies import current_user, require_role
from . import service
from .schemas import TicketCreate, TicketRead, TicketAssign, TicketStatus, CommentCreate, CommentRead
router=APIRouter(prefix="/api/tickets",tags=["tickets"])
@router.post("",response_model=TicketRead,status_code=201)
async def create(data:TicketCreate,db:AsyncSession=Depends(get_db),user=Depends(require_role("client","admin"))):
    return await service.create_ticket(db,data,user)
@router.get("",response_model=list[TicketRead])
async def list_all(offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100),status:str|None=None,priority:str|None=None,db:AsyncSession=Depends(get_db),user=Depends(current_user)):
    return await service.list_tickets(db,offset,limit,status,priority)
@router.get("/{ticket_id}",response_model=TicketRead)
async def detail(ticket_id:int,db:AsyncSession=Depends(get_db),user=Depends(current_user)):
    return await service.get_ticket_or_404(db,ticket_id)
@router.patch("/{ticket_id}/assign",response_model=TicketRead)
async def assign(ticket_id:int,data:TicketAssign,db:AsyncSession=Depends(get_db),user=Depends(require_role("admin"))):
    return await service.assign_ticket(db,ticket_id,data.assignee_id)
@router.patch("/{ticket_id}/status",response_model=TicketRead)
async def status(ticket_id:int,data:TicketStatus,db:AsyncSession=Depends(get_db),user=Depends(require_role("agent","admin"))):
    return await service.change_status(db,ticket_id,data.status)
@router.post("/{ticket_id}/comments",response_model=CommentRead,status_code=201)
async def add_comment(ticket_id:int,data:CommentCreate,db:AsyncSession=Depends(get_db),user=Depends(current_user)):
    return await service.add_comment(db,ticket_id,user,data.text)
@router.get("/{ticket_id}/comments",response_model=list[CommentRead])
async def get_comments(ticket_id:int,db:AsyncSession=Depends(get_db),user=Depends(current_user)):
    return await service.comments(db,ticket_id)
