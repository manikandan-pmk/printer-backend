from sqlalchemy import Column, Integer, String, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.config.database import Base
import enum

class JobStatus(str, enum.Enum):
    Pending = "Pending"
    Validating = "Validating"
    GCodeGen = "G-Code Gen"
    Assigned = "Assigned"
    InProgress = "In Progress"
    Completed = "Completed"
    Failed = "Failed"

class PrintJob(Base):
    __tablename__ = "print_jobs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    job_reference = Column(String(50), nullable=False) # e.g., 'J-882'
    assigned_printer_id = Column(Integer, ForeignKey("printers.id", ondelete="SET NULL"), nullable=True)
    status = Column(Enum(JobStatus), default=JobStatus.Pending)
    estimated_duration_mins = Column(Integer, nullable=False)
    actual_duration_mins = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)