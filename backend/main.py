import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import types
from agent import github_card_agent
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card
import uvicorn

app = FastAPI(title="GitHub Dev Card Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    app_name="github_dev_card_generator",
    agent=github_card_agent,
    session_service=session_service,
    memory_service=memory_service,
    auto_create_session=True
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
        response_text = ""
        async for event in runner.run_async(
            user_id=username,
            session_id=session_id,
            new_message=types.Content(
                parts=[types.Part(text=f"Generate a dev card for {username}")],
                role="user"
            )
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
        
        # The agent should have called save_card.
        # We'll check if the file exists to be sure.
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
            "agent_response": response_text
        }
    except Exception as e:
        # FALLBACK: If Gemini quota is exhausted (429) or Agent fails, 
        # execute the sequence manually in Python code.
        agent_error_str = str(e)
        print(f"Agent failed ({agent_error_str}). Falling back to manual pipeline...")
        try:
            github_data = await scrape_github(username)
            analysis = await analyze_profile(github_data)
            html = generate_card_html(username, github_data, analysis)
            save_card(username, html)
            
            return {
                "status": "success",
                "username": username,
                "card_url": f"/static/cards/{username}.html",
                "html": html,
                "agent_response": "I've generated your card using my direct processing pipeline (Gemini was temporarily unavailable).",
                "agent_error": agent_error_str
            }
        except Exception as fallback_error:
            raise HTTPException(status_code=500, detail=f"Both Agent and Fallback failed: {fallback_error}")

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
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
