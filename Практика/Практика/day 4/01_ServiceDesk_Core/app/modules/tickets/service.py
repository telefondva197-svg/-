from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.events import event_bus, TicketCreatedEvent, TicketStatusChangedEvent
from app.modules.users.service import get_user_by_id
from . import repository
from .models import Ticket, TicketComment
from .schemas import TicketCreate
async def create_ticket(db: AsyncSession, data: TicketCreate, author):
    ticket=Ticket(**data.model_dump(), author_id=author.id)
    ticket=await repository.add_ticket(db,ticket)
    await event_bus.publish(TicketCreatedEvent(ticket.id,ticket.priority,ticket.author_id))
    return ticket
async def list_tickets(db, offset=0, limit=20, status_filter=None, priority=None):
    return await repository.list_tickets(db,offset,limit,status_filter,priority)
async def get_ticket_or_404(db,ticket_id):
    ticket=await repository.get_ticket(db,ticket_id)
    if not ticket: raise HTTPException(status_code=404,detail="Заявка не найдена")
    return ticket
async def assign_ticket(db,ticket_id,assignee_id):
    ticket=await get_ticket_or_404(db,ticket_id)
    agent=await get_user_by_id(db,assignee_id)
    if not agent or agent.role not in ("agent","admin") or not agent.is_active:
        raise HTTPException(status_code=400,detail="Исполнитель должен быть активным agent или admin")
    ticket.assignee_id=assignee_id
    await db.commit(); await db.refresh(ticket)
    return ticket
async def change_status(db,ticket_id,status):
    ticket=await get_ticket_or_404(db,ticket_id)
    ticket.status=status
    await db.commit(); await db.refresh(ticket)
    await event_bus.publish(TicketStatusChangedEvent(ticket.id,ticket.author_id,ticket.assignee_id,status))
    return ticket
async def add_comment(db,ticket_id,author,text):
    await get_ticket_or_404(db,ticket_id)
    return await repository.add_comment(db,TicketComment(ticket_id=ticket_id,author_id=author.id,text=text.strip()))
async def comments(db,ticket_id):
    await get_ticket_or_404(db,ticket_id)
    return await repository.list_comments(db,ticket_id)
