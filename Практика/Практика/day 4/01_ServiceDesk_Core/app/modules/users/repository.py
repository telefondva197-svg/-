from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import User
async def get_by_email(db: AsyncSession, email: str):
    return await db.scalar(select(User).where(User.email == email.lower()))
async def get_by_id(db: AsyncSession, user_id: int):
    return await db.get(User, user_id)
async def add(db: AsyncSession, user: User):
    db.add(user); await db.commit(); await db.refresh(user); return user
