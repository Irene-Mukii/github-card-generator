import asyncio
import json
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

async def test_end_to_end():
    username = "google" # Using 'google' as a test case
    print(f"--- Testing end-to-end for username: {username} ---")
    
    # 1. Scrape
    print("Step 1: Scraping GitHub...")
    github_data = await scrape_github(username)
    print(f"Scraped data for: {github_data['name']}")
    
    # 2. Analyze
    print("Step 2: Analyzing profile with Gemini...")
    analysis = await analyze_profile(github_data)
    print(f"Analysis: {json.dumps(analysis, indent=2)}")
    
    # 3. Generate HTML
    print("Step 3: Generating HTML card...")
    html = generate_card_html(username, github_data, analysis)
    print(f"HTML generated (length: {len(html)})")
    
    # 4. Save Card
    print("Step 4: Saving card...")
    path = save_card(username, html)
    print(f"Card saved to: {path}")
    
    print("--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_end_to_end())
