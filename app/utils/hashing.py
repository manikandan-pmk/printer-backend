# app/utils/hashing.py
import bcrypt

def hash_password(password: str) -> str:
    # bcrypt requires bytes, so we encode the string
    pwd_bytes = password.encode('utf-8')
    
    # 🔥 FIX: truncate to 72 bytes
    if len(pwd_bytes) > 72:
        pwd_bytes = pwd_bytes[:72]
        
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(pwd_bytes, salt)
    
    # Return as a decoded string so it stores nicely in your database
    return hashed_password.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    pwd_bytes = plain_password.encode('utf-8')
    
    if len(pwd_bytes) > 72:
        pwd_bytes = pwd_bytes[:72]
        
    # The hashed password from the DB needs to be bytes for the check
    hashed_bytes = hashed_password.encode('utf-8')
    
    return bcrypt.checkpw(pwd_bytes, hashed_bytes)