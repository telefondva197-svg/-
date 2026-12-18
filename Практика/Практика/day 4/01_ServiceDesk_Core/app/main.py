from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.database import engine, Base
# Import all ORM modules so their tables are registered in shared metadata.
from app.modules.users import models as user_models
from app.modules.tickets import models as ticket_models
from app.modules.sla import models as sla_models
from app.modules.notifications import models as notification_models
from app.modules.users.router import router as users_router
from app.modules.tickets.router import router as tickets_router
from app.modules.sla.router import router as sla_router
from app.modules.notifications.router import router as notifications_router
from app.modules.sla.service import register_handlers as register_sla_handlers
from app.modules.notifications.service import register_handlers as register_notification_handlers

@asynccontextmanager
async def lifespan(app:FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    register_sla_handlers()
    register_notification_handlers()
    yield
    await engine.dispose()

app=FastAPI(title="ServiceDesk Core",version="1.0.0",lifespan=lifespan)
@app.exception_handler(404)
async def not_found(request:Request,exc):
    return JSONResponse(status_code=404,content={"error":{"code":404,"message":"Ресурс не найден"}})
@app.exception_handler(403)
async def forbidden(request:Request,exc):
    return JSONResponse(status_code=403,content={"error":{"code":403,"message":"Доступ запрещён"}})
app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(sla_router)
app.include_router(notifications_router)
@app.get("/health",tags=["system"])
async def health():
    return {"status":"ok"}
