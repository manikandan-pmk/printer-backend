from fastapi import FastAPI , HTTPException ,Depends,APIRouter
from app.schema.userschema import userSchema
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.controller.usercontroller import (
    createUser,
    getuser,
    getByEmail,
    deleteByEmail,
    login
)
from app.config.database import Base,engine



router= APIRouter()

@router.post("/register")
def create_user(user:userSchema,db:Session=Depends(get_db)):
    create = createUser(db,user)
    return create

@router.post("/login")
def logins(user:userSchema,db:Session=Depends(get_db)):
    userlogin = login(db,user)
    return userlogin

@router.get("/user")
def get_user(db:Session=Depends(get_db)):
    getusers = getuser(db)
    
    return getusers

@router.get("/user/{user_email}")
def getemailuser(user_email:str,db=Session(Depends(get_db))):
    getemail = getByEmail(db,user_email)
    
    return getemail

@router.delete("user/{user_email}")
def deletebyemail(user_email:str,db:Session=Depends(get_db)):
    delete = deleteByEmail(db,user_email)
    
    return delete

