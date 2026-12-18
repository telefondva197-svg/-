from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from . import service
from .schemas import UserCreate, UserLogin, UserRead, TokenRead
router = APIRouter(prefix="/api/users", tags=["users"])
@router.post("/register", response_model=UserRead, status_code=201)
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    return await service.register(db, data)
@router.post("/login", response_model=TokenRead)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    return {"access_token": await service.authenticate(db, data)}
