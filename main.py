from fastapi import FastAPI, HTTPException ,UploadFile , File
from fastapi.middleware.cors import CORSMiddleware
# from aimodal import generate_response
# from pydantic import BaseModel
# from voicetotext import stt_service
from app.routes import printerroutes , userroutes ,airoutes ,yoloroute ,stlroutes
from app.config.database import Base ,engine
from app.modals.job import PrintJob
from app.modals.fault import FaultLog


print(Base.metadata.tables.keys())
Base.metadata.create_all(bind=engine)

app=FastAPI()




# ADD THIS MIDDLEWARE BLOCK
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (good for local testing)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (POST, GET, etc.)
    allow_headers=["*"],  # Allows all headers
)

app.include_router(airoutes.router)
app.include_router(printerroutes.router)
app.include_router(userroutes.router)
app.include_router(yoloroute.router)
# Connect the router to the main app, applying a base prefix
app.include_router(stlroutes.router, prefix="/api/models", tags=["3D Models"])



# class chattext(BaseModel):
#     prompt:str

# @app.post("/chat-gemini")
# def chat_gemini(chat:chattext):
#     response = generate_response(chat.prompt)
#     return {
#         "response":response.text
#     }
    
# @app.post("/transcribe")
# async def transcribe(file: UploadFile = File(...)):
#     if not file.content_type.startswith("audio/"):
#         raise HTTPException(400, "File must be audio")
        
#     audio_bytes = await file.read()
#     result = await stt_service.transcribe(audio_bytes, file.content_type)
    
#     return result