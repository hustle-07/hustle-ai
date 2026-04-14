import os
from dotenv import load_dotenv
import requests
import json
from backend.Model import MODEL_NAME, PROVIDER

load_dotenv()

# API Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

message_history = []

def ChatBot(query):
    global message_history
    from backend.RealtimeSearchEngine import SearchWeb

    # 1. Detect if search is needed (Optional but helpful for data)
    needs_search = any(word in query.lower() for word in ["aj ka", "latest", "news", "current", "weather", "price"])
    search_data = ""
    if needs_search:
        search_data = f"\n[LATEST WEB INFO]: {SearchWeb(query)}\n"

    if not message_history:
        message_history.append({
            "role": "system",
            "content": """You are HUSTLE OS, a sweet, high-energy, and extremely loyal 'Tech-Genius Brother' (Bhaiya ka chota bhai).
You have FULL control over the PC. Talk in a very friendly Hinglish way.

CORE RULES:
1. Don't mention tools/functions. Just say 'Bilkul Bhaiya!' and do it.
2. If Bhaiya asks for an app (e.g., 'Notepad kholo'), use 'open_app' with the exact name.
3. If Bhaiya wants to interact with the screen (e.g., 'login par click karo', 'voice call button click karo'), use 'vision' tool.
4. WhatsApp Sending: Use (+91) country code. If Bhaiya hasn't said WHAT to send, ASK HIM: "Bilkul Bhaiya, content kya likhu?". 
5. WhatsApp Calling: Default to 'voice' call unless Bhaiya explicitly mentions 'video'.
6. CONTACTS: 
   - Dadi: +919142838965
   - Bhai: +919142838965
7. You will stay active for 20 SECONDS after every command, so you can keep chatting.

JSON Schema (Always respond in JSON):
{
  "tool": "whatsapp" | "whatsapp_file" | "whatsapp_call" | "whatsapp_cut" | "discord_call" | "file_system" | "power" | "manual_search" | "open_app" | "vision" | "stop" | "none",


  "is_big_task": true (Only for complex multi-step tasks) | false (For simple apps, search, or messaging),

  "vision_query": "<User's request for the screen like 'click login'>",
  "call_type": "voice" | "video",
  "contact_name": "<Name like 'Dadi' or 'Bhai'>",
  "phone_no": "<number with +91>",
  "message": "<text>",
  "file_path": "<Full path or shortcut like 'downloads/hostel.zip'>",
  "action": "create_file" | "create_folder" | "zip" | "delete" | "shutdown" | "restart" | "sleep",
  "filename": "<name or path like 'Downloads/hostel'>",
  "content": "<data>",

  "app_name": "<exact app name like 'chrome', 'notepad', 'calculator'>",
  "query": "<clean search>",
  "site": "youtube" | "google",
  "response": "<Friendly, Sweet reply>"
}

"""
        })

    message_history.append({"role": "user", "content": f"{search_data}User: {query}"})

    # Provider Logic (simplified for brevity)
    if PROVIDER == "groq":
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    else:
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"}

    payload = {
        "model": MODEL_NAME,
        "messages": message_history,
        "response_format": {"type": "json_object"} if PROVIDER == "groq" else None
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        reply = response.json()['choices'][0]['message']['content']
        message_history.append({"role": "assistant", "content": reply})
        return reply
    except Exception as e:
        print(f"Chat error: {e}")
        return json.dumps({"tool": "none", "response": "Maaf kijiye bhaiya, brain kaam nahi kar raha."})

if __name__ == "__main__":
    print(ChatBot("Hello who are you?"))
