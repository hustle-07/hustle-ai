import speech_recognition as sr
import os

def SpeechToText(timeout=None, phrase_limit=15, target="Command"):
    recognizer = sr.Recognizer()
    
    # ULTRA SENSITIVITY: Lower value = more sensitive (50 is very low)
    recognizer.energy_threshold = 50 
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold = 0.6
    recognizer.non_speaking_duration = 0.4
    
    try:
        with sr.Microphone() as source:
            # Let's show the mic name to be sure
            print(f"[MIC] --> Using: {source.list_microphone_names()[source.device_index] if source.device_index is not None else 'Default'}")
            print(f"[LISTENING FOR: {target}] --> Speak now...")
            
            # Recalibrate only for wake word or first command of session
            if target != "COMMAND":
                recognizer.adjust_for_ambient_noise(source, duration=0.25)
            
            print(f"[DEBUG] --> Mic Sensitivity Threshold: {int(recognizer.energy_threshold)}")


            
            # Use a safety timeout if none provided to prevent total hang
            actual_timeout = timeout if timeout is not None else 15
            
            try:
                audio = recognizer.listen(source, timeout=actual_timeout, phrase_time_limit=phrase_limit)
            except sr.WaitTimeoutError:
                print("[IDLE] --> No sound detected, searching again...")
                return ""
            
        print("\n[ANALYZING...] --> Processing your voice...")
        
        try:
            # English-India (handles many accents better)
            query = recognizer.recognize_google(audio, language='en-in')
            
            # --- PHONETIC REPLACEMENT LAYER ---
            # Correct common mishearings for HUSTLE
            corrections = {
                "jeep": "zip",
                "holder": "folder",
                "hostel": "hustle",
                "ziping": "zipping",
                "trishna": "krishna",
                "christina": "krishna",
                "vatsup": "whatsapp",
                "vatsapp": "whatsapp",
                "what's up": "whatsapp"
            }
            
            clean_query = query.lower()
            for misheard, correct in corrections.items():
                clean_query = clean_query.replace(misheard, correct)
            
            # Remove repeated words (Deduplication)
            words = clean_query.split()
            deduped_words = []
            if words:
                deduped_words.append(words[0])
                for i in range(1, len(words)):
                    if words[i] != words[i-1]: # Only keep if different from previous word
                        deduped_words.append(words[i])
            clean_query = " ".join(deduped_words)
                
            if clean_query != query.lower():
                print(f"[FIXED] --> '{query}' corrected to '{clean_query}'")
                query = clean_query

                
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            print("[ERROR] --> Internet issue or service down.")
            return ""
            
        if query:
            print(f"HUSTLE heard: {query}")
            return query.lower()

        
        return ""

    except Exception as e:
        # Don't print "Mic Issue" every time it fails to hear something
        if "timeout" not in str(e).lower():
            print(f"[ERROR] --> Mic Issue: {e}")
        return ""

if __name__ == "__main__":
    print(SpeechToText())
