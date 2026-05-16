import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google_adk import Runner, InMemorySessionService, InMemoryMemoryService
from agent import github_card_agent
import uvicorn

app = FastAPI(title="GitHub Dev Card Generator")

# Ensure static directory exists
CARDS_DIR = os.path.join(os.path.dirname(__file__), "static", "cards")
os.makedirs(CARDS_DIR, exist_ok=True)

# Mount static files to serve the cards
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize ADK Services
session_service = InMemorySessionService()
memory_service = InMemoryMemoryService()

# Create the Runner
runner = Runner(
    agent=github_card_agent,
    session_service=session_service,
    memory_service=memory_service
)

class GenerateRequest(BaseModel):
    username: str

@app.post("/generate")
async def generate_card(request: GenerateRequest):
    username = request.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")
    
    # We use the username as the session ID to maintain history/context per user if needed
    session_id = f"session_{username}"
    
    try:
        # Run the agent via the runner
        # The agent's tools (save_card) will persist the HTML to static/cards/{username}.html
        response = await runner.run(
            message=f"Generate a dev card for {username}",
            session_id=session_id
        )
        
        # The agent should return the path or a confirmation. 
        # We'll also check if the file exists to be sure.
        card_file = os.path.join(CARDS_DIR, f"{username}.html")
        if not os.path.exists(card_file):
            raise HTTPException(status_code=500, detail=f"Agent failed to generate card file for {username}")
        
        with open(card_file, "r", encoding="utf-8") as f:
            html_content = f.read()
            
        return {
            "status": "success",
            "username": username,
            "card_url": f"/static/cards/{username}.html",
            "html": html_content,
            "agent_response": response.text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/card/{username}", response_class=HTMLResponse)
async def get_card(username: str):
    card_file = os.path.join(CARDS_DIR, f"{username}.html")
    if not os.path.exists(card_file):
        raise HTTPException(status_code=404, detail="Card not found. Please generate it first.")
    
    return FileResponse(card_file)

@app.get("/")
async def root():
    return {"message": "GitHub Dev Card Generator API is running"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
