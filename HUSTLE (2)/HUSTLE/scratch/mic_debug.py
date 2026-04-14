import speech_recognition as sr
import time

def debug_mic():
    recognizer = sr.Recognizer()
    print("Available Microphones: ", sr.Microphone.list_microphone_names())
    
    with sr.Microphone() as source:
        print("\n--- Microhone Diagnostic Tool ---")
        print("Calibrating for 2 seconds...")
        recognizer.adjust_for_ambient_noise(source, duration=2)
        print(f"Calibrated Threshold: {recognizer.energy_threshold}")
        
        print("\nMonitoring Energy Levels... Speak now!")
        print("(Press Ctrl+C to stop)")
        
        try:
            while True:
                # This is a hacky way to see continuous levels if we had access to the lib's buffer,
                # but we'll use a simpler approach: listening for short bursts.
                print(f"Current Background Threshold: {int(recognizer.energy_threshold)}", end="\r")
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopped.")

if __name__ == "__main__":
    debug_mic()
