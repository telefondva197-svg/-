from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from .models import NotificationLog
async def log_notification(recipient_id,message,channel="console"):
    async with AsyncSessionLocal() as db:
        row=NotificationLog(recipient_id=recipient_id,message=message,channel=channel)
        db.add(row); await db.commit(); await db.refresh(row)
        print(f"[NOTIFICATION] recipient={recipient_id}: {message}")
        return row
async def list_for_user(user_id):
    async with AsyncSessionLocal() as db:
        return list((await db.scalars(select(NotificationLog).where(NotificationLog.recipient_id==user_id).order_by(NotificationLog.id.desc()))).all())
