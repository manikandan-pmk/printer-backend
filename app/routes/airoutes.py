from fastapi import APIRouter , Request ,Depends
from sqlalchemy.orm import Session
from app.controller.aicontroller import generate_response
from app.config.database import get_db ,Base,engine
from app.schema.aischema import aichatSchema


router=APIRouter()

@router.post("/chat")
def createChat (request:Request,aichat:aichatSchema,db:Session=Depends(get_db)):
    
    token = request.headers.get("Authorization")  # Bearer token
    result = generate_response(db,aichat,token)
    return result
    