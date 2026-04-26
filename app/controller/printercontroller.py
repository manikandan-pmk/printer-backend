from sqlalchemy.orm import Session
from app.modals.printer import Printer
from app.schema.printers import PrinterCreate


def create_printer(db: Session, printer: PrinterCreate):
    # **printer.model_dump() unpacks the Pydantic schema automatically 
    # Note: If you are using Pydantic v1, use **printer.dict() instead
    db_printer = Printer(**printer.model_dump())
    
    db.add(db_printer)
    db.commit()
    db.refresh(db_printer)

    return db_printer

def get_printers(db: Session,user_id:int):
    # Renamed variable to 'printers' to reflect that it returns a list
    printers = db.query(Printer).filter(Printer.user_id==user_id).all()
    return printers

def get_printer_by_id(db: Session, printer_id: int):
    # Renamed variable to snake_case
    printer = db.query(Printer).filter(Printer.id == printer_id).first()
    return printer

def getprinterbyuser(db:Session , user_id:int):
    printer = db.query(Printer).filter(Printer.user_id == user_id).first()
    return printer

def delete_by_id(db: Session, printer_id: int):
    # 1. Filter the record
    # 2. Call .delete()
    # 3. Commit the changes
    deleted_count = db.query(Printer).filter(Printer.id == printer_id).delete()
    db.commit()
    
    # Returns the number of rows deleted (1 if successful, 0 if it didn't exist)
    return deleted_count