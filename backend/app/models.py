from datetime import datetime, date
from sqlalchemy import String, Integer, Float, Boolean, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base
class Alert(Base):
    __tablename__='alerts'
    id:Mapped[int]=mapped_column(primary_key=True)
    origin:Mapped[str]=mapped_column(String(8))
    destination_name:Mapped[str]=mapped_column(String(100),default='ANYWHERE')
    destination_codes:Mapped[str]=mapped_column(Text,default='')
    region:Mapped[str]=mapped_column(String(40),default='WORLD')
    departure_start:Mapped[date]=mapped_column(Date)
    departure_end:Mapped[date]=mapped_column(Date)
    min_days:Mapped[int]=mapped_column(Integer,default=7)
    max_days:Mapped[int]=mapped_column(Integer,default=15)
    max_price:Mapped[float]=mapped_column(Float)
    active:Mapped[bool]=mapped_column(Boolean,default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class Price(Base):
    __tablename__='prices'
    id:Mapped[int]=mapped_column(primary_key=True)
    alert_id:Mapped[int|None]=mapped_column(ForeignKey('alerts.id'),nullable=True,index=True)
    origin:Mapped[str]=mapped_column(String(8))
    destination:Mapped[str]=mapped_column(String(8))
    departure_date:Mapped[date]=mapped_column(Date)
    return_date:Mapped[date]=mapped_column(Date)
    price:Mapped[float]=mapped_column(Float)
    currency:Mapped[str]=mapped_column(String(3),default='BRL')
    provider:Mapped[str]=mapped_column(String(32))
    recorded_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
