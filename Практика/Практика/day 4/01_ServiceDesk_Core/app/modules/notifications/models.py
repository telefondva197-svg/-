from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base
class NotificationLog(Base):
    __tablename__="notification_logs"
    id:Mapped[int]=mapped_column(Integer,primary_key=True)
    recipient_id:Mapped[int]=mapped_column(Integer,index=True)
    message:Mapped[str]=mapped_column(Text)
    channel:Mapped[str]=mapped_column(String(20),default="console")
    sent_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
