from jose import jwt ,JWTError, ExpiredSignatureError
import os
from dotenv import load_dotenv
from datetime import datetime , timedelta
from fastapi import Header ,HTTPException

load_dotenv()

SECRET_KEY =os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_DAYS =int(os.getenv("ACCESS_TOKEN_EXPIRE_DAYS"))

def create_token(data:dict):
    to_encode = data.copy()
    
    expire = datetime.utcnow()+timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp":expire})
    
    token = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return token 

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload

    except ExpiredSignatureError:
        return {"error": "Token expired"}

    except JWTError:
        return {"error": "Invalid token"}

    
    
def middleware(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Token missing")

    if authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
    else:
        raise HTTPException(status_code=401, detail="Invalid token format")

    payload = verify_token(token)

    if not payload or "error" in payload:
        raise HTTPException(
            status_code=401,
            detail=payload.get("error", "Unauthorized")
        )

    return payload  # return decoded user data