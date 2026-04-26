from sqlalchemy.orm import Session
from app.modals.usermodal import User
from app.schema.userschema import userSchema
from app.utils.hashing import hash_password,verify_password
from fastapi import HTTPException
from app.utils.auth import create_token


def createUser(db:Session ,user:userSchema):
    hashingpassword = hash_password(user.password)
    print("PASSWORD LENGTH:", len(user.password))
    print("PASSWORD:", user.password)
    create =User(
        name=user.name,
        email=user.email,
        password = hashingpassword
    )
    db.add(create)
    db.commit()
    db.refresh(create)
    
    return create

def login(db:Session ,user:userSchema):
    email = db.query(User).filter(User.email == user.email ).first()
    
    if not email:
        raise HTTPException (status_code=404, detail="Email not found")
    
    if not verify_password(user.password,email.password):
        raise HTTPException (status_code=400 , detail="Password is incorrect" )
    
    token =create_token ({
        "id":email.id,
        "email":email.email
        
    })
    
    return {
        "token":token,
        "messsage":"Login Success"
    }
    

def getuser(db:Session):
    get = db.query(User).all()
    
    return get

def getByEmail(user_email:str,db:Session):
    getbyemail = db.query(User).filter(User.email == user_email ).first()
    
    return getbyemail

def deleteByEmail (user_email:str,db:Session):
    deletebyemail = db.query(User).filter(User.email == user_email).delete()
    
    db.commit()
    
    return deletebyemail

