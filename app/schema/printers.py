# app/schemas/printer_schema.py

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.schema.enum_schema import PrinterStatus
from app.schema.job_schema import PrintJobResponse
from app.schema.fault_schema import FaultLogResponse


class PrinterCreate(BaseModel):
    
    name: str
    status: Optional[PrinterStatus] = PrinterStatus.Idle
    user_id: int


class PrinterUpdate(BaseModel):
    name: Optional[str]
    status: Optional[PrinterStatus]
    progress_percentage: Optional[int]
    eta_minutes: Optional[int]


class PrinterResponse(BaseModel):
    id: str
    name: str
    status: PrinterStatus
    current_job_id: Optional[int]
    progress_percentage: int
    eta_minutes: Optional[int]
    last_updated: datetime
    user_id: int

    class Config:
        from_attributes = True


# 🔥 Optional nested
class PrinterWithRelations(PrinterResponse):
    active_job: Optional[PrintJobResponse]
    faults: List[FaultLogResponse] = []