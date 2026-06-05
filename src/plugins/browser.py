from langchain.tools import tool
from playwright.sync_api import sync_playwright

@tool
def search_web(query: str) -> str:
    """Searches the web using a headless browser and returns a summary of the results.
    Useful for finding current information, looking up documentation, or answering general questions."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            # Simple duckduckgo search for scraping
            page.goto(f"https://html.duckduckgo.com/html/?q={query}")
            
            # Extract result snippets
            results = page.locator(".result__snippet").all_text_contents()
            browser.close()
            
            if results:
                return f"Search Results for '{query}':\n" + "\n- ".join(results[:5])
            return "No results found."
    except Exception as e:
        return f"Error during web search: {str(e)}"

@tool
def read_webpage(url: str) -> str:
    """Extracts the main text content from a given URL using a headless browser."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=15000)
            
            # Very basic extraction (in production, Readability.js is better)
            text_content = page.evaluate("() => document.body.innerText")
            browser.close()
            
            # Truncate to avoid context limit issues
            return text_content[:4000] + "\n...[truncated]"
    except Exception as e:
        return f"Error reading webpage: {str(e)}"

@tool
def take_screenshot(url: str, output_path: str = "screenshot.png") -> str:
    """Takes a full-page screenshot of a given URL and saves it locally."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=30000)
            page.screenshot(path=output_path, full_page=True)
            browser.close()
            return f"Screenshot saved successfully to {output_path}"
    except Exception as e:
        return f"Error taking screenshot: {str(e)}"

def get_browser_tools():
    return [search_web, read_webpage, take_screenshot]
