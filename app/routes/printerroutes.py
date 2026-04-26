from fastapi import FastAPI,APIRouter , Depends , HTTPException
from app.schema.printers import PrinterCreate
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.controller.printercontroller import (
    get_printers,
    create_printer,
    get_printer_by_id,
    delete_by_id,
    getprinterbyuser
)

from app.config.database import Base,engine
from app.utils.auth import middleware





router = APIRouter()

@router.post("/printer")
def create(printer: PrinterCreate,db:Session = Depends(get_db)):
    return create_printer(db,printer)

@router.get("/printer")
def get(db:Session=Depends(get_db),user=Depends(middleware)):
    user_id = user.get("id")
    return get_printers(db,user_id)

@router.get("/printer/{printer_id}")
def getbyid(printer_id:int,db:Session=Depends(get_db)):
    printer = get_printer_by_id(db,printer_id)
    
    if not printer:
        raise HTTPException (status_code=404 , detail="printer not found")
    
    return printer

@router.get("/printer/{user_id}")
def getbyuserid(user_id:int,db:Session=Depends(get_db)):
    get = getprinterbyuser(db, user_id)
    
    if not get:
        raise HTTPException (status_code=404 , detail="user nas no printers")
    
    return get

@router.delete("/printer/{printer_id}")
def deletebyId(printer_id:int, db:Session=Depends(get_db)):
    printer = delete_by_id(db,printer_id)
    
    if not printer:
        raise HTTPException (status_code=404,detail="printer not found")
    
    return printer