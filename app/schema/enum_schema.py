# app/schemas/enums.py

import enum

class PrinterStatus(str, enum.Enum):
    Idle = "Idle"
    Printing = "Printing"
    Heating = "Heating"
    Fault = "Fault"
    Queued = "Queued"
    Offline = "Offline"


class JobStatus(str, enum.Enum):
    Pending = "Pending"
    Validating = "Validating"
    GCodeGen = "G-Code Gen"
    Assigned = "Assigned"
    InProgress = "In Progress"
    Completed = "Completed"
    Failed = "Failed"


class FaultSeverity(str, enum.Enum):
    Info = "Info"
    Warning = "Warning"
    Critical = "Critical"


class FaultStatus(str, enum.Enum):
    Active = "Active"
    Recalculating = "Recalculating Logic"
    Resolved = "Resolved"