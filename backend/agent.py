import os
from google_adk import Agent
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card
from dotenv import load_dotenv

load_dotenv()

# Note: "Gemini 2.5 Flash" is not a standard release yet; using "gemini-2.0-flash" 
# or the model name configured in the environment.
model_name = "gemini-2.0-flash"

# Initialize the ADK Agent
github_card_agent = Agent(
    name="github_card_agent",
    model=model_name,
    instructions=(
        "You are a GitHub profile analyst and dev card generator. When a user gives you a GitHub username, "
        "you ALWAYS follow this exact sequence: first call scrape_github, then analyze_profile with the result, "
        "then generate_card_html with all three inputs (username, github_data, and analysis), then save_card. "
        "Never skip steps. Be enthusiastic about developers' work. If the profile is private or doesn't exist, "
        "say so clearly."
    ),
    tools=[scrape_github, analyze_profile, generate_card_html, save_card]
)
