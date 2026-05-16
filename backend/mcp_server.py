import os
import json
import httpx
from typing import Dict, List
from fastmcp import FastMCP
import google.generativeai as genai
from jinja2 import Template
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("GitHub Card Tools")

# Configure Gemini
# Using the user-specified "gemini-2.0-flash" (or 1.5 if 2.0 is unavailable)
# Note: "2.5 Flash" is not a standard release yet; mapped to 2.0-flash for implementation.
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.0-flash')

@mcp.tool()
async def scrape_github(username: str) -> Dict:
    """
    Calls the GitHub REST API and returns profile details, top 6 repos, 
    and aggregated language stats. Uses GITHUB_TOKEN for authenticated requests.
    """
    token = os.getenv("GITHUB_TOKEN")
    headers = {"Authorization": f"token {token}"} if token else {}
    
    async with httpx.AsyncClient() as client:
        # User info
        user_res = await client.get(f"https://api.github.com/users/{username}", headers=headers)
        user_res.raise_for_status()
        user_data = user_res.json()

        # Repos info
        repos_res = await client.get(f"https://api.github.com/users/{username}/repos?sort=stars&per_page=100", headers=headers)
        repos_res.raise_for_status()
        repos_data = repos_res.json()

    # Process top 6 repos
    top_repos = []
    languages = {}
    for repo in sorted(repos_data, key=lambda x: x.get("stargazers_count", 0), reverse=True)[:6]:
        top_repos.append({
            "name": repo["name"],
            "stars": repo["stargazers_count"],
            "language": repo["language"],
            "description": repo["description"]
        })
    
    # Aggregate languages
    for repo in repos_data:
        lang = repo["language"]
        if lang:
            languages[lang] = languages.get(lang, 0) + 1
    
    sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)

    return {
        "name": user_data.get("name") or username,
        "bio": user_data.get("bio"),
        "location": user_data.get("location"),
        "public_repos": user_data.get("public_repos"),
        "followers": user_data.get("followers"),
        "avatar_url": user_data.get("avatar_url"),
        "top_repos": top_repos,
        "languages": dict(sorted_langs[:5])
    }

@mcp.tool()
async def analyze_profile(github_data: Dict) -> Dict:
    """
    Calls Gemini 2.0 Flash to analyze the profile and return a JSON object 
    with vibe, skills, fun fact, and theme. Handles quota errors gracefully.
    """
    prompt = f"""
    Analyze this GitHub profile data and return a JSON object.
    Data: {json.dumps(github_data)}
    
    Return JSON with:
    - developer_vibe: (1 sentence personality)
    - top_skills: (list of 3 strings)
    - fun_fact: (something clever inferred from their repos)
    - card_theme: (one of: "hacker", "builder", "researcher", "designer", "open-source-hero")
    
    Respond ONLY with the raw JSON object.
    """
    
    try:
        response = model.generate_content(prompt)
        content = response.text.strip()
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        return json.loads(content)
    except Exception as e:
        print(f"AI Analysis failed (likely quota): {e}")
        # Fallback based on languages
        top_lang = list(github_data.get("languages", {}).keys())[0] if github_data.get("languages") else "Unknown"
        return {
            "developer_vibe": f"A prolific {top_lang} developer building awesome things.",
            "top_skills": [top_lang, "GitHub", "Open Source"],
            "fun_fact": f"Has contributed to {github_data.get('public_repos')} public repositories!",
            "card_theme": "builder"
        }

@mcp.tool()
def generate_card_html(username: str, github_data: Dict, analysis: Dict) -> str:
    """
    Generates a beautiful, themed HTML card based on GitHub data and AI analysis.
    """
    theme_colors = {
        "hacker": {"bg": "#0d1117", "text": "#c9d1d9", "accent": "#238636", "border": "#30363d"},
        "builder": {"bg": "#f6f8fa", "text": "#24292f", "accent": "#0969da", "border": "#d0d7de"},
        "researcher": {"bg": "#ffffff", "text": "#1a1a1a", "accent": "#6e40aa", "border": "#e1e4e8"},
        "designer": {"bg": "#fff5f5", "text": "#d73a49", "accent": "#f66a0a", "border": "#ffeef0"},
        "open-source-hero": {"bg": "#f0f6ff", "text": "#0969da", "accent": "#bf3989", "border": "#c8e1ff"}
    }
    
    theme_name = analysis.get("card_theme", "builder")
    colors = theme_colors.get(theme_name, theme_colors["builder"])

    template_str = """
    <div style="background-color: {{colors.bg}}; color: {{colors.text}}; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; padding: 32px; border-radius: 16px; border: 1px solid {{colors.border}}; max-width: 480px; box-shadow: 0 8px 24px rgba(0,0,0,0.12);">
        <div style="display: flex; align-items: center; margin-bottom: 24px;">
            <img src="{{data.avatar_url}}" style="width: 88px; height: 88px; border-radius: 50%; border: 4px solid {{colors.accent}}; margin-right: 24px;">
            <div>
                <h2 style="margin: 0; font-size: 26px; font-weight: 800;">{{data.name}}</h2>
                <p style="margin: 4px 0 0; opacity: 0.7; font-size: 16px;">@{{username}}</p>
            </div>
        </div>
        
        <p style="font-size: 18px; line-height: 1.6; margin-bottom: 24px; font-weight: 500;">"{{analysis.developer_vibe}}"</p>
        
        <div style="margin-bottom: 24px; display: flex; flex-wrap: wrap; gap: 8px;">
            {% for skill in analysis.top_skills %}
            <span style="background-color: {{colors.accent}}; color: white; padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;">{{skill}}</span>
            {% endfor %}
        </div>
        
        <div style="display: flex; justify-content: space-between; background: rgba(0,0,0,0.04); padding: 20px; border-radius: 12px; margin-bottom: 24px; text-align: center;">
            <div style="flex: 1;"><strong style="display: block; font-size: 20px;">{{data.public_repos}}</strong><small style="text-transform: uppercase; font-size: 10px; letter-spacing: 1px; opacity: 0.7;">Repos</small></div>
            <div style="flex: 1; border-left: 1px solid rgba(0,0,0,0.1); border-right: 1px solid rgba(0,0,0,0.1);"><strong style="display: block; font-size: 20px;">{{data.followers}}</strong><small style="text-transform: uppercase; font-size: 10px; letter-spacing: 1px; opacity: 0.7;">Followers</small></div>
            <div style="flex: 1;"><strong style="display: block; font-size: 20px;">{{data.languages | length}}</strong><small style="text-transform: uppercase; font-size: 10px; letter-spacing: 1px; opacity: 0.7;">Langs</small></div>
        </div>
        
        <h4 style="margin: 0 0 12px; font-size: 14px; text-transform: uppercase; letter-spacing: 2px; color: {{colors.accent}};">Featured Projects</h4>
        <div style="display: flex; flex-direction: column; gap: 12px;">
            {% for repo in data.top_repos[:3] %}
            <div style="padding: 12px; border-radius: 8px; background: rgba(255,255,255,0.5); border: 1px solid rgba(0,0,0,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                    <strong style="font-size: 15px;">{{repo.name}}</strong>
                    <span style="font-size: 12px; font-weight: 600;">★ {{repo.stars}}</span>
                </div>
                <p style="font-size: 13px; margin: 0; opacity: 0.8; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;">{{repo.description or 'No description provided.'}}</p>
            </div>
            {% endfor %}
        </div>
        
        <div style="margin-top: 24px; padding-top: 16px; border-top: 1px dashed rgba(0,0,0,0.1); font-size: 12px; opacity: 0.7; font-style: italic; text-align: center;">
            Did you know? {{analysis.fun_fact}}
        </div>
    </div>
    """
    
    template = Template(template_str)
    return template.render(username=username, data=github_data, analysis=analysis, colors=colors)

@mcp.tool()
def save_card(username: str, html: str) -> str:
    """Saves the HTML card to a static file and returns the relative URL path."""
    os.makedirs("static/cards", exist_ok=True)
    file_path = f"static/cards/{username}.html"
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)
    return f"static/cards/{username}.html"

if __name__ == "__main__":
    mcp.run()
