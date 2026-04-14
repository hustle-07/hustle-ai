import webbrowser
import urllib.parse

from duckduckgo_search import DDGS

def SearchWeb(query):
    print(f"HUSTLE: Searching live web for '{query}'...")
    try:
        with DDGS() as ddgs:
            # Using text search
            results = list(ddgs.text(query, max_results=3))
            
            if not results:
                # Try simple search as backup
                results = list(ddgs.chat(f"What is the current information for: {query}?"))
                return f"Summary: {results}"
                
            search_data = ""
            for i, result in enumerate(results):
                title = result.get('title', 'No Title')
                body = result.get('body', 'No Description')
                link = result.get('href', '#')
                search_data += f"\n- {title}: {body} (Source: {link})\n"
            
            return search_data
    except Exception as e:
        print(f"Web Search Error: {e}")
        return "System error while fetching live data. Please try again in a moment."

def OpenYouTube(video_query=None):
    if video_query:
        query_encoded = urllib.parse.quote_plus(video_query)
        url = f"https://www.youtube.com/results?search_query={query_encoded}"
    else:
        url = "https://www.youtube.com"
    webbrowser.open(url)

def OpenURL(url_query):
    # Mapping common names to URLs
    url_map = {
        "github": "https://www.github.com",
        "facebook": "https://www.facebook.com",
        "instagram": "https://www.instagram.com",
        "chatgpt": "https://chat.openai.com",
        "whatsapp": "https://web.whatsapp.com",
        "gmail": "https://mail.google.com"
    }
    
    # Try to find a match in the map
    target_url = None
    for key in url_map:
        if key in url_query.lower():
            target_url = url_map[key]
            break
            
    if target_url:
        webbrowser.open(target_url)
        return True
    elif "." in url_query: # Simple check for a domain
        webbrowser.open(f"https://{url_query}")
        return True
    return False
