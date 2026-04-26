from sqlalchemy import Column, String, ForeignKey, Enum, DateTime, Text,Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.config.database import Base
import enum

class FaultSeverity(str, enum.Enum):
    Info = "Info"
    Warning = "Warning"
    Critical = "Critical"

class FaultStatus(str, enum.Enum):
    Active = "Active"
    Recalculating = "Recalculating Logic"
    Resolved = "Resolved"

class FaultLog(Base):
    __tablename__ = "fault_logs"

    id = Column(String(20), primary_key=True, index=True) # e.g., 'F-102'
    printer_id = Column(Integer, ForeignKey("printers.id", ondelete="CASCADE"), nullable=True)
    issue_description = Column(Text, nullable=False)
    severity = Column(Enum(FaultSeverity), default=FaultSeverity.Warning)
    status = Column(Enum(FaultStatus), default=FaultStatus.Active)
    
    logged_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    printer = relationship("Printer", back_populates="faults")