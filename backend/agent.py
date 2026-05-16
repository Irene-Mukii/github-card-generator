import os
import google.generativeai as genai
from google.adk import Agent
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card
from dotenv import load_dotenv

load_dotenv()

def get_best_model():
    """Discovers available models and returns the best flash model."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return "gemini-1.5-flash" # Default fallback
    
    genai.configure(api_key=api_key)
    try:
        available_models = [m.name.replace("models/", "") for m in genai.list_models() 
                            if "generateContent" in m.supported_generation_methods]
        
        # Priority list
        priorities = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-flash-latest"]
        for model in priorities:
            if model in available_models:
                print(f"Agent using discovered model: {model}")
                return model
        
        return available_models[0] if available_models else "gemini-1.5-flash"
    except Exception as e:
        print(f"Model discovery failed: {e}. Falling back to 1.5-flash")
        return "gemini-1.5-flash"

# Discover the best available model
model_name = get_best_model()

# Initialize the ADK Agent
github_card_agent = Agent(
    name="github_card_agent",
    model=model_name,
    instruction=(
        "You are a GitHub profile analyst and dev card generator. When a user gives you a GitHub username, "
        "you ALWAYS follow this exact sequence: first call scrape_github, then analyze_profile with the result, "
        "then generate_card_html with all three inputs (username, github_data, and analysis), then save_card. "
        "IMPORTANT: You have persistent memory. Always check for and respect the user's stored 'card_preferences' "
        "(theme, languages, dark/light mode) from previous sessions to provide a consistent experience. "
        "If a user previously preferred a specific style, use it again unless they ask for a change. "
        "Be enthusiastic about developers' work. If the profile is private or doesn't exist, say so clearly."
    ),
    tools=[scrape_github, analyze_profile, generate_card_html, save_card]
)
