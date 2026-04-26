from app.config.database import sessionLocal
from mcp.server.fastmcp import FastMCP
from app.modals.printer import Printer
from app.schema.printers import PrinterCreate
from contextvars import ContextVar
from app.tool.context import current_user_id

mcp = FastMCP("printer_project")

@mcp.tool()
def get_printers() -> list[dict]:
    """Retrieves printers for the logged-in user only."""

    db = sessionLocal()
    try:
        user_id = current_user_id.get()   # ✅ GET USER

        if not user_id:
            return [{"error": "Unauthorized"}]

        printers = db.query(Printer)\
            .filter(Printer.user_id == user_id)\
            .all()

        return [
            {
                "id": p.id,
                "printer_name": p.printer_name,
                "printer_status": p.printer_status,
                "remaining_time": p.remaining_time,
                "queue": p.queue,
                "is_fault": p.is_fault
            }
            for p in printers
        ]

    except Exception as e:
        print(f"🚨 DATABASE ERROR IN TOOL: {e}")
        return [{"error": str(e)}]

    finally:
        db.close()
     
@mcp.tool()
def addPrinters(printer: PrinterCreate):
    """Add printer for logged-in user"""

    db = sessionLocal()
    try:
        user_id = current_user_id.get()

        if not user_id:
            return {"error": "Unauthorized"}

        data = printer.model_dump()

        # ✅ Inject user_id from JWT
        data["user_id"] = user_id

        new_printer = Printer(**data)

        db.add(new_printer)
        db.commit()
        db.refresh(new_printer)

        return {
            "id": new_printer.id,
            "printer_name": new_printer.name,
            "printer_status": new_printer.status,
            "remaining_time": new_printer.time,
            "queue": new_printer.queue,
            "is_fault": new_printer.is_fault,
            
        }

    except Exception as e:
        db.rollback()
        return {"error": str(e)}

    finally:
        db.close()