import asyncio
import edge_tts
import os
import pygame
import queue
import threading
import uuid
from dotenv import load_dotenv

# Hide pygame welcome message
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

load_dotenv()

# Voice configuration
VOICE = "hi-IN-MadhurNeural"

# Queue for handling speech requests sequentially
SPEECH_QUEUE = queue.Queue()

def _speech_worker():
    import time
    while True:
        text = SPEECH_QUEUE.get()
        if text is None:
            break
        
        unique_id = str(uuid.uuid4())[:8]
        audio_file = f"speech_{unique_id}.mp3"
        
        try:
            # Generate Audio
            communicate = edge_tts.Communicate(text, VOICE)
            asyncio.run(communicate.save(audio_file))
            
            # Play Audio
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            
            sound = pygame.mixer.Sound(audio_file)
            sound.play()
            
            while pygame.mixer.get_busy():
                time.sleep(0.1)
            
            # Clean up object reference
            del sound
            
            # Delete file
            time.sleep(0.2)
            if os.path.exists(audio_file):
                os.remove(audio_file)
                
        except Exception as e:
            print(f"Speech Worker Error: {e}")
        finally:
            SPEECH_QUEUE.task_done()

# Start the speech worker thread
worker_thread = threading.Thread(target=_speech_worker, daemon=True)
worker_thread.start()

def TextToSpeech(text):
    """Adds a text message to the speech queue."""
    if text:
        print(f"HUSTLE: {text}")
        SPEECH_QUEUE.put(text)

if __name__ == "__main__":
    TextToSpeech("Hustle system is now active.")
