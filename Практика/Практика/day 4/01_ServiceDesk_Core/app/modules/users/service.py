from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import hash_password, verify_password, create_access_token
from . import repository
from .models import User
from .schemas import UserCreate, UserLogin
async def register(db: AsyncSession, data: UserCreate):
    if await repository.get_by_email(db, data.email):
        raise HTTPException(status_code=409, detail="Пользователь с таким email уже существует")
    user = User(email=data.email.lower(), hashed_password=hash_password(data.password),
                full_name=data.full_name.strip(), role="client", is_active=True)
    return await repository.add(db, user)
async def authenticate(db: AsyncSession, data: UserLogin):
    user = await repository.get_by_email(db, data.email)
    if not user or not user.is_active or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return create_access_token(str(user.id))
async def get_user_by_id(db: AsyncSession, user_id: int):
    return await repository.get_by_id(db, user_id)
