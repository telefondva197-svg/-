from datetime import datetime, timezone
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from .models import SLARecord
async def create_record(ticket_id,deadline,author_id):
    async with AsyncSessionLocal() as db:
        record=SLARecord(ticket_id=ticket_id,author_id=author_id,deadline_at=deadline,is_breached=False)
        db.add(record); await db.commit(); await db.refresh(record); return record
async def overdue_records(now=None):
    now=now or datetime.now(timezone.utc)
    async with AsyncSessionLocal() as db:
        rows=(await db.scalars(select(SLARecord).where(SLARecord.deadline_at<=now,SLARecord.is_breached.is_(False)))).all()
        return list(rows)
async def mark_breached(record):
    async with AsyncSessionLocal() as db:
        current=await db.get(SLARecord,record.id)
        if current:
            current.is_breached=True; await db.commit()
            return current
