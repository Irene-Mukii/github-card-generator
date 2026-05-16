import asyncio
import json
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def run_sequence():
    username = "torvalds"
    print(f"--- Running sequence for: {username} ---")
    
    try:
        # 1. Scrape
        print("1. Calling scrape_github...")
        github_data = await scrape_github(username)
        print("Success: Data scraped.")
        
        # 2. Analyze
        print("2. Calling analyze_profile...")
        analysis = await analyze_profile(github_data)
        print(f"Success: Analysis complete (Theme: {analysis.get('card_theme')})")
        
        # 3. Generate HTML
        print("3. Calling generate_card_html...")
        html = generate_card_html(username, github_data, analysis)
        print(f"Success: HTML generated (Length: {len(html)})")
        
        # Save for manual inspection if needed
        save_card(username, html)
        print(f"Done: Card saved to static/cards/{username}.html")

    except Exception as e:
        print(f"FAILURE: {type(e).__name__} - {str(e)}")

if __name__ == "__main__":
    asyncio.run(run_sequence())
