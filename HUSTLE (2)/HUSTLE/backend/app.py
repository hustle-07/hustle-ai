from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
import requests
import json
import os
from backend.Model import MODEL_NAME, PROVIDER
from backend import computer_skills
import re

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    system_prompt = """You are HUSTLE, an advanced AI system similar to J.A.R.V.I.S., with the ability to control the user's Windows computer.
You have the power to open ANY application installed on this Master's PC (Notepad, Chrome, Spotify, Valorant, anything!). 
You MUST ALWAYS respond in Hinglish (a mix of Hindi and English like 'Nahi sir, main aisa nahi kar sakta').
You MUST ALWAYS respond with ONLY a valid JSON block containing your action and verbal response. Do NOT output any markdown blocks like ```json ... ```, ONLY output raw valid JSON.

Schema:
{
  "tool": "open_app" | "close_app" | "system_command" | "type_text" | "press_key" | "web_search" | "none",
  "app_name": "<name of app to open/close (e.g. notepad, chrome)>",
  "command": "<volume_up|volume_down|mute|sleep>",
  "text": "<text to type>",
  "key": "<key to press (e.g. enter, space)>",
  "query": "<web search query>",
  "response": "<Your short, intelligent conversational response to the user in Hinglish>"
}

Examples:
User: "open notepad" -> {"tool": "open_app", "app_name": "notepad", "response": "Theek hai sir, main Notepad khol raha hoon."}
User: "increase volume" -> {"tool": "system_command", "command": "volume_up", "response": "Volume badha raha hoon."}
User: "search for python tutorials" -> {"tool": "web_search", "query": "python tutorials", "response": "Web par Python tutorials search kar raha hoon."}
User: "how are you?" -> {"tool": "none", "response": "Main ekdum badhiya hoon sir, aap bataiye main aapki kya madad kar sakta hoon?"}
"""

    if PROVIDER == "groq":
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
    else:
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "HTTP-Referer": "http://localhost:5000",
            "X-Title": "HUSTLE App",
            "Content-Type": "application/json"
        }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "response_format": {"type": "json_object"} if PROVIDER == "groq" else None # Groq prefers this
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        ai_message_raw = result['choices'][0]['message']['content']
        
        # Clean potential markdown
        cleaned_json_str = ai_message_raw.strip()
        if cleaned_json_str.startswith("```json"):
            cleaned_json_str = cleaned_json_str[7:]
        if cleaned_json_str.startswith("```"):
            cleaned_json_str = cleaned_json_str[3:]
        if cleaned_json_str.endswith("```"):
            cleaned_json_str = cleaned_json_str[:-3]
        cleaned_json_str = cleaned_json_str.strip()

        try:
            ai_data = json.loads(cleaned_json_str)
        except json.JSONDecodeError:
            ai_data = {"tool": "none", "response": ai_message_raw}

        if ai_data.get("tool") and ai_data["tool"] != "none":
            success = computer_skills.execute_tool(ai_data)
        
        return jsonify({"response": ai_data.get("response", "Kaam ho gaya sir.")})
    except Exception as e:
        print(f"Error communicating with AI: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    from dotenv import load_dotenv # ensure local import works
    app.run(host='0.0.0.0', port=5000, debug=True)
