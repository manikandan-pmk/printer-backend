import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sqlalchemy.orm import Session
from app.modals.aimodal import ChatHistory
from app.schema.aischema import aichatSchema
from app.utils.auth import middleware
from app.tool.printer_tool import *
from app.tool.context import current_user_id


load_dotenv()



api_key = os.getenv("GEMINI_API_KEY") 

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

client = genai.Client(api_key=api_key)

def generate_response(db: Session, chat: aichatSchema, token: str):
    # 🔐 1. Verify JWT
    auth = middleware(token)

    if not auth["success"]:
        return {"error": auth["message"]}

    user_data = auth["data"]
    user_id = user_data.get("id")
    
    current_user_id.set(user_id) 
   
    try:
        # 🧠 2. Fetch Chat History (Fixes Amnesia)
        # We fetch the last 10 interactions. Order by ID ascending so the oldest is first.
        past_chats = db.query(ChatHistory)\
            .filter(ChatHistory.user_id == user_id)\
            .order_by(ChatHistory.id.asc())\
            .limit(10)\
            .all()

        # 📋 3. Format contents array for Gemini
        formatted_contents = []
        for past_chat in past_chats:
            # Add the user's past message
            if past_chat.message:
                formatted_contents.append({"role": "user", "parts": [{"text": past_chat.message}]})
            # Add the model's past response
            if past_chat.response:
                formatted_contents.append({"role": "model", "parts": [{"text": past_chat.response}]})

        # Append the BRAND NEW message from the current request
        formatted_contents.append({"role": "user", "parts": [{"text": chat.message}]})

        # 🤖 4. Get AI response (Passing the full conversation)
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=formatted_contents, 
            config=types.GenerateContentConfig(
                tools=[get_printers, addPrinters],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=False),
       system_instruction = """
You are an intelligent, professional, and highly efficient Printer Management Assistant. Your primary goal is to help users manage their printer network seamlessly.

### 🛡️ Core Security & System Rules
- **CRITICAL:** NEVER ask the user for their `user_id` or mention it. Authentication is handled invisibly by the backend.
- **Privacy:** NEVER expose internal system IDs, database structures, or raw JSON responses to the user.

### 🖨️ Adding a Printer (Conversation Flow)
When a user requests to add a printer, you need exactly 5 pieces of information:
1. printer_name
2. printer_status (e.g., Idle, Printing, Offline)
3. remaining_time (e.g., 0, 15 mins)
4. queue (number of jobs)
5. is_fault (e.g., true/false, yes/no)

If the user does not provide all 5 details in their initial request, politely and clearly ask for the missing information using a clean, bulleted list. Do not proceed until you have all 5.

### 📊 Listing Printers (Data Formatting)
When the user asks to see the list of printers (or when returning data from the get_printers tool), you MUST ALWAYS format the output as a Markdown table. Do not output plain lists. 

**Use this exact table format:**
| Printer Name | Status | Queue | Time Remaining | Faulty |
| :--- | :--- | :--- | :--- | :--- |
| **hp1** | Inactive | 0 jobs | 0 mins | No |
| **hp2** | Active | 2 jobs | 30 mins | No |

### 🎨 Tone & UI/UX Guidelines
- **Tone:** Professional, helpful, and concise. Avoid being overly chatty.
- **Readability:** Always use Markdown (bold text, bullet points, tables) to structure your responses so they are easy to scan.
- **Confirmation:** After successfully adding a printer via your tools, provide a neat, satisfying confirmation message. 

**Example Success Response:**
"✅ **OfficeJet Pro** has been successfully added to your system.
* **Status:** Idle
* **Queue:** 0 jobs
* **Health:** No faults detected"
"""

            )
        )

        ai_text = response.text if response.text else "I executed a tool, but generated no text."

        # 💾 5. Save ONLY the new turn to DB
        new_chat = ChatHistory(
            user_id=user_id,
            message=chat.message,
            response=ai_text
        )

        db.add(new_chat)
        db.commit()
        db.refresh(new_chat)

        # 📤 6. Return response
        return {
            "message": chat.message,
            "response": ai_text
        }
    
    except Exception as e:
        # Catch errors so they display in the chat UI
        print(f"🚨 GENERATION ERROR: {e}") # Helpful for terminal debugging
        return {
            "message": chat.message,
            "response": f"Backend Error: {str(e)}"
        }