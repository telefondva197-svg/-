from datetime import datetime, timezone
from app.core.security import hash_password, verify_password
from app.core.events import EventBus, TicketCreatedEvent
from app.modules.sla.constants import HOURS

def test_password_hashing():
    hashed=hash_password("StrongPass123")
    assert hashed != "StrongPass123"
    assert verify_password("StrongPass123",hashed)
    assert not verify_password("wrong",hashed)

def test_sla_hours():
    assert HOURS=={"high":2,"medium":8,"low":24}

def test_event_bus():
    import asyncio
    bus=EventBus()
    seen=[]
    async def handler(event): seen.append(event.ticket_id)
    bus.subscribe(TicketCreatedEvent,handler)
    asyncio.run(bus.publish(TicketCreatedEvent(42,"high",1)))
    assert seen==[42]
