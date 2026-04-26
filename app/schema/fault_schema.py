# app/schemas/fault_schema.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schema.enum_schema import FaultSeverity, FaultStatus


class FaultLogCreate(BaseModel):
    id: str
    printer_id: Optional[str]
    issue_description: str
    severity: Optional[FaultSeverity] = FaultSeverity.Warning


class FaultLogUpdate(BaseModel):
    status: Optional[FaultStatus]
    resolved_at: Optional[datetime]


class FaultLogResponse(BaseModel):
    id: str
    printer_id: Optional[str]
    issue_description: str
    severity: FaultSeverity
    status: FaultStatus
    logged_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True