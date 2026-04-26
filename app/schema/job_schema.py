# app/schemas/job_schema.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schema.enum_schema import JobStatus


class PrintJobCreate(BaseModel):
    job_reference: str
    estimated_duration_mins: int
    assigned_printer_id: Optional[str] = None


class PrintJobUpdate(BaseModel):
    status: Optional[JobStatus]
    actual_duration_mins: Optional[int]


class PrintJobResponse(BaseModel):
    id: int
    job_reference: str
    assigned_printer_id: Optional[str]
    status: JobStatus
    estimated_duration_mins: int
    actual_duration_mins: Optional[int]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True