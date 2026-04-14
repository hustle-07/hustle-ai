from backend.ComputerVision import encode_image, VISION_MODEL_NAME
import requests
import os
import json

base64_image = encode_image('Data/coord_check.png')
headers = {
    'Authorization': f'Bearer {os.getenv("GROQ_API_KEY")}',
    'Content-Type': 'application/json'
}
prompt = 'Find the coordinates of the Voice Call (telephone icon) and Video Call (camera icon) in the top right of the WhatsApp window. Return JSON: {"voice": [x, y], "video": [x, y], "window_size": [w, h]}'
payload = {
    'model': VISION_MODEL_NAME,
    'messages': [
        {
            'role': 'user', 
            'content': [
                {'type': 'text', 'text': prompt},
                {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{base64_image}'}}
            ]
        }
    ],
    'max_tokens': 500
}
response = requests.post('https://api.groq.com/openai/v1/chat/completions', headers=headers, json=payload)
print(response.text)
