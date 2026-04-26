from pydantic import BaseModel

class aichatSchema(BaseModel):
    message:str
    user_id:int