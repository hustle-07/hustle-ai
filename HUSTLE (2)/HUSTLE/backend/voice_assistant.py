import speech_recognition as sr
import pyttsx3
import requests
import json
import os
from backend import computer_skills
from backend.Model import MODEL_NAME, PROVIDER
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

def init_engine():
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id) 
    engine.setProperty('rate', 170)
    return engine

def speak(text, engine):
    print(f"HUSTLE: {text}")
    engine.say(text)
    engine.runAndWait()

def listen(recognizer, mic):
    with mic as source:
        print("\nListening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)
    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio)
        print(f"User said: {query}")
        return query
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"Speech service error: {e}")
        return ""

def ask_ai(user_message):
    system_prompt = """You are HUSTLE, an advanced AI system similar to J.A.R.V.I.S., with the ability to control the user's Windows computer.
You MUST ALWAYS respond in Hinglish (a mix of Hindi and English).
You MUST ALWAYS respond with ONLY a valid JSON block containing your action and verbal response. Do NOT output any markdown blocks like ```json ... ```, ONLY output raw valid JSON.

Schema:
{
  "tool": "open_app" | "close_app" | "system_command" | "type_text" | "press_key" | "web_search" | "none",
  "app_name": "<name of app to open/close>",
  "command": "<volume_up|volume_down|mute|sleep>",
  "text": "<text to type>",
  "key": "<key to press>",
  "query": "<web search query>",
  "response": "<Your short voice response to the user in Hinglish>"
}"""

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
            "X-Title": "HUSTLE Agent",
            "Content-Type": "application/json"
        }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "response_format": {"type": "json_object"} if PROVIDER == "groq" else None
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        ai_message_raw = result['choices'][0]['message']['content']
        
        cleaned = ai_message_raw.strip()
        if cleaned.startswith("```json"): cleaned = cleaned[7:]
        if cleaned.startswith("```"): cleaned = cleaned[3:]
        if cleaned.endswith("```"): cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            return json.loads(cleaned)
        except:
            return {"tool": "none", "response": ai_message_raw}
    except Exception as e:
        print(f"API Error: {e}")
        return {"tool": "none", "response": "Maaf kijiye sir, API se connect karne mein problem ho rahi hai."}

def main():
    print("Initializing HUSTLE Voice Assistant...")
    engine = init_engine()
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    
    speak("HUSTLE system online aur taiyar hai. Main aapki kya madad kar sakta hoon?", engine)
    
    while True:
        query = listen(recognizer, mic)
        if not query:
            continue
            
        if "sleep" in query.lower() and "hustle" in query.lower():
            speak("Offline ja raha hoon. Alvida sir.", engine)
            break
            
        ai_response = ask_ai(query)
        tool = ai_response.get("tool", "none")
        verbal_response = ai_response.get("response", "Kaam ho gaya sir.")
        
        speak(verbal_response, engine)
        
        if tool and tool != "none":
            success = computer_skills.execute_tool(ai_response)
            if not success:
                speak("Maaf kijiye sir, main ye kaam nahi kar pa raha hoon.", engine)

if __name__ == "__main__":
    main()
