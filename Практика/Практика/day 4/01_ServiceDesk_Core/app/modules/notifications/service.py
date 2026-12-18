from app.core.events import event_bus, TicketStatusChangedEvent, SLABreachedEvent
from .repository import log_notification
async def on_status_changed(event:TicketStatusChangedEvent):
    targets={event.author_id}
    if event.assignee_id: targets.add(event.assignee_id)
    for recipient in targets:
        await log_notification(recipient,f"Статус заявки #{event.ticket_id} изменён: {event.status}")
async def on_sla_breached(event:SLABreachedEvent):
    if event.author_id:
        await log_notification(event.author_id,f"Нарушен срок SLA заявки #{event.ticket_id}")
    if event.assignee_id:
        await log_notification(event.assignee_id,f"Нарушен срок SLA заявки #{event.ticket_id}")
def register_handlers():
    event_bus.subscribe(TicketStatusChangedEvent,on_status_changed)
    event_bus.subscribe(SLABreachedEvent,on_sla_breached)
