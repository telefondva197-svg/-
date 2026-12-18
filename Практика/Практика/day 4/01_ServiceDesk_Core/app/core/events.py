from collections import defaultdict
from typing import Any, Callable, Awaitable
Handler = Callable[[Any], Awaitable[None]]
class EventBus:
    def __init__(self):
        self._handlers: dict[type, list[Handler]] = defaultdict(list)
    def subscribe(self, event_type: type, handler: Handler):
        self._handlers[event_type].append(handler)
    async def publish(self, event: Any):
        for handler in self._handlers[type(event)]:
            await handler(event)

class TicketCreatedEvent:
    def __init__(self, ticket_id: int, priority: str, author_id: int):
        self.ticket_id, self.priority, self.author_id = ticket_id, priority, author_id
class TicketStatusChangedEvent:
    def __init__(self, ticket_id: int, author_id: int, assignee_id: int | None, status: str):
        self.ticket_id, self.author_id, self.assignee_id, self.status = ticket_id, author_id, assignee_id, status
class SLABreachedEvent:
    def __init__(self, ticket_id: int, author_id: int, assignee_id: int | None):
        self.ticket_id, self.author_id, self.assignee_id = ticket_id, author_id, assignee_id

event_bus = EventBus()
