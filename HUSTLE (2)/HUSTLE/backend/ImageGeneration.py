import requests
import os
from PIL import Image

def GenerateImage(prompt):
    print(f"Generating Image for: {prompt}")
    try:
        # Clean prompt for URL
        query = prompt.replace(' ', '%20')
        url = f"https://image.pollinations.ai/prompt/{query}"
        
        response = requests.get(url)
        response.raise_for_status()
        
        image_path = os.path.join(os.path.dirname(__file__), '..', 'Frontend', 'Files', 'GeneratedImage.jpg')
        
        with open(image_path, 'wb') as file:
            file.write(response.content)
            
        print("Image successfully generated.")
        
        # Automatically open the image to show the user
        img = Image.open(image_path)
        img.show()
        return True
    except Exception as e:
        print(f"Failed to generate image: {e}")
        return False

if __name__ == "__main__":
    GenerateImage("A hyper realistic futuristic Jarvis core glowing blue")
