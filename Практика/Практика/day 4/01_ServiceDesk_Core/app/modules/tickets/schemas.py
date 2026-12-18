from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=1, max_length=5000)
    priority: Literal["low", "medium", "high"] = "medium"
class TicketAssign(BaseModel):
    assignee_id: int
class TicketStatus(BaseModel):
    status: Literal["new", "in_progress", "resolved", "closed"]
class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    priority: str
    status: str
    author_id: int
    assignee_id: int | None
    created_at: datetime
class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ticket_id: int
    author_id: int
    text: str
    created_at: datetime
