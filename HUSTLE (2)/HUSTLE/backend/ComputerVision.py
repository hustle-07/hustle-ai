import os
import base64
import requests
import pyautogui
from PIL import Image
from io import BytesIO
from backend.Model import VISION_MODEL_NAME
from dotenv import load_dotenv

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def capture_screen():
    raw_path = os.path.join(os.path.dirname(__file__), "..", "Data", "screen_raw.png")
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    
    # Capture
    screenshot = pyautogui.screenshot()
    
    # Convert to RGB (Crucial: Removes alpha channel which vision models often hate)
    screenshot = screenshot.convert("RGB")
    
    # Max size 1024 to keep it small and fast
    max_size = (1024, 1024)
    screenshot.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    final_path = os.path.join(os.path.dirname(__file__), "..", "Data", "screen.jpg")
    screenshot.save(final_path, format="JPEG", quality=85, optimize=True)
    return final_path

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def PerformVisionTask(query, silent=False):
    print(f"Vision Task: {query}")
    # Get original screen size for scaling
    orig_w, orig_h = pyautogui.size()
    
    screenshot_path = capture_screen()
    
    # Get current resized image size
    with Image.open(screenshot_path) as img:
        resized_w, resized_h = img.size
        
    base64_image = encode_image(screenshot_path)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
    The user wants to perform an action on their screen.
    Query: {query}
    
    Image Resolution: {resized_w}x{resized_h}
    
    Analyze the image and respond in the following JSON format:
    {{
        "action": "click" or "type" or "none",
        "coordinates": [x, y],
        "text": "text to type if action is type",
        "reasoning": "short explanation"
    }}
    
    Find the exact center coordinates [x, y] on the provided {resized_w}x{resized_h} image.
    Only return raw JSON. No markdown.
    """

    payload = {
        "model": VISION_MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 1024
    }

    try:
        response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=30)
        if response.status_code != 200:
            print(f"Groq API Error Details: {response.text}")
            response.raise_for_status()

        data = response.json()
        result_text = data['choices'][0]['message']['content'].strip()
        
        # Strip code blocks
        if result_text.startswith("```"):
            result_text = result_text.replace("```json", "").replace("```", "").strip()
            
        import json
        result = json.loads(result_text)
        
        coords = result.get('coordinates')
        if not coords or coords == [0, 0] or coords == [None, None]:
            if not silent:
                from backend.TextToSpeech import TextToSpeech
                TextToSpeech(f"Maaf kijiye Bhaiya, mujhe '{query}' screen par nahi dikh raha.")
            return "Element not found"

        # Scaling back to monitor resolution
        x_scaled = int(coords[0] * (orig_w / resized_w))
        y_scaled = int(coords[1] * (orig_h / resized_h))
        
        print(f"Action Executed: {result['action']} at {x_scaled}, {y_scaled}")
        
        # Move SAFELY
        pyautogui.moveTo(x_scaled, y_scaled, duration=0.2)
        
        if result['action'] == "click":
            pyautogui.click()
        elif result['action'] == "type":
            pyautogui.click()
            pyautogui.write(result['text'], interval=0.02)
            
        if not silent:
            from backend.TextToSpeech import TextToSpeech
            TextToSpeech(f"{result['reasoning']}")
            
        return f"Done! {result['reasoning']}"
        
    except Exception as e:
        print(f"Vision Full Error: {e}")
        return "Sorry sir, screen analyze nahi kar pa raha hoon."

if __name__ == "__main__":
    # Test
    # PerformVisionTask("Click on the chrome icon")
    pass
