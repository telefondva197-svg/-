from datetime import datetime, timedelta, timezone
from app.core.events import event_bus, TicketCreatedEvent, SLABreachedEvent
from . import repository
from .constants import HOURS
async def on_ticket_created(event:TicketCreatedEvent):
    deadline=datetime.now(timezone.utc)+timedelta(hours=HOURS[event.priority])
    await repository.create_record(event.ticket_id,deadline,event.author_id)
async def check_overdue():
    rows=await repository.overdue_records()
    for row in rows:
        await repository.mark_breached(row)
        await event_bus.publish(SLABreachedEvent(row.ticket_id,row.author_id,None))
    return len(rows)
def register_handlers():
    event_bus.subscribe(TicketCreatedEvent,on_ticket_created)
