from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Ticket, TicketComment
async def add_ticket(db, ticket):
    db.add(ticket); await db.commit(); await db.refresh(ticket); return ticket
async def get_ticket(db, ticket_id):
    return await db.get(Ticket, ticket_id)
async def list_tickets(db, offset=0, limit=20, status_filter=None, priority=None):
    stmt=select(Ticket)
    if status_filter: stmt=stmt.where(Ticket.status==status_filter)
    if priority: stmt=stmt.where(Ticket.priority==priority)
    return list((await db.scalars(stmt.order_by(Ticket.created_at.desc()).offset(offset).limit(limit))).all())
async def add_comment(db, comment):
    db.add(comment); await db.commit(); await db.refresh(comment); return comment
async def list_comments(db, ticket_id):
    return list((await db.scalars(select(TicketComment).where(TicketComment.ticket_id==ticket_id).order_by(TicketComment.id))).all())
