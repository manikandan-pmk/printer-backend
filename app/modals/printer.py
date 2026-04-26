from sqlalchemy import Column, String, Integer, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.config.database import Base
import enum

class PrinterStatus(str, enum.Enum):
    Idle = "Idle"
    Printing = "Printing"
    Heating = "Heating"
    Fault = "Fault"
    Queued = "Queued"
    Offline = "Offline"

class Printer(Base):
    __tablename__ = "printers"

    id = Column(Integer, primary_key=True, index=True,autoincrement=True) # e.g., '01', '02'
    name = Column(String(50), nullable=False)
    status = Column(Enum(PrinterStatus), default=PrinterStatus.Idle)
    current_job_id = Column(Integer, ForeignKey("print_jobs.id"), nullable=True)
    progress_percentage = Column(Integer, default=0)
    eta_minutes = Column(Integer, nullable=True)
    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    user_id = Column(Integer,ForeignKey("users.id"),nullable=False )
    
    user = relationship("User",back_populates="printers")

    # Relationships
    faults = relationship("FaultLog", back_populates="printer")
    active_job = relationship("PrintJob", foreign_keys=[current_job_id])