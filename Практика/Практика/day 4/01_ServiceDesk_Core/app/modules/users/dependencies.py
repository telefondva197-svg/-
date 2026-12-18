from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import decode_access_token
from app.core.database import get_db
from .service import get_user_by_id
security = HTTPBearer(auto_error=False)
async def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security),
                       db: AsyncSession = Depends(get_db)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Требуется Bearer JWT")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (KeyError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Недействительный токен")
    user = await get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Пользователь не найден или отключён")
    return user
def require_role(*roles: str):
    async def checker(user=Depends(current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Недостаточно прав")
        return user
    return checker
