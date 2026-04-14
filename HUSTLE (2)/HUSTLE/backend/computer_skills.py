import os
import webbrowser
import pyautogui
import time
import subprocess
import pyperclip
import re
from AppOpener import open as open_app_cmd, close as close_app_cmd, give_appnames

from backend.TextToSpeech import TextToSpeech

import threading

# Global Cancellation Event for interrupting tasks
CANCEL_EVENT = threading.Event()

def stop_all_tasks():
    print("!!! STOP SIGNAL RECEIVED !!!")
    CANCEL_EVENT.set()
    time.sleep(0.5)
    # No way to kill current thread easily without check-ins, 
    # but we will check CANCEL_EVENT in long tools.

def open_application(app_name):

    print(f"Executing: open {app_name}")
    name = app_name.lower().strip()
    
    # 1. First, search for a LOCAL installed app
    apps_dict = list_installed_apps()
    installed_apps = [str(app).lower() for app in apps_dict]
    
    match = None
    # Exact match first
    if name in installed_apps:
        match = name
    else:
        # Partial match
        for app in installed_apps:
            if name in app:
                match = app
                break
            
    if match:
        try:
            print(f"Found local app match: {match}")
            TextToSpeech(f"Theek hai Bhaiya, {match} system par khol raha hoon.")
            open_app_cmd(match, match_closest=True)
            return True
        except Exception as e:
            print(f"Local open failed for '{match}': {e}")

    # 2. If NO local app, check if it's a popular website (Web Fallback)
    websites = ["youtube", "google", "facebook", "instagram", "github", "chatgpt", "gmail", "whatsapp", "discord"]
    for site in websites:
        if site in name:
            TextToSpeech(f"Theek hai Bhaiya, {site} system par nahi mil raha, toh main web par khol raha hoon.")
            from backend.computer_skills import manual_web_search
            return manual_web_search("", site=site) # Empty query to just open site

            
    # 3. Last resort - common URL or generic web search
    from backend.RealtimeSearchEngine import OpenURL, SearchWeb
    if OpenURL(name):
        return True
    else:
        return SearchWeb(name)

def list_installed_apps():
    try:
        apps = give_appnames()
        return apps
    except Exception as e:
        print(f"Error listing apps: {e}")
        return []

def close_application(app_name):
    print(f"Executing: close {app_name}")
    try:
        close_app_cmd(app_name, match_closest=True)
        return True
    except Exception as e:
        print(f"Failed to close '{app_name}': {e}")
        return False

def execute_system_command(command):
    command = command.lower()
    print(f"System command: {command}")
    try:
        if 'volume_up' in command or 'volume up' in command:
            pyautogui.press("volumeup", presses=5)
        elif 'volume_down' in command or 'volume down' in command:
            pyautogui.press("volumedown", presses=5)
        elif 'mute' in command:
            pyautogui.press("volumemute")
        elif 'sleep' in command:
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        else:
            return False
        return True
    except Exception as e:
        print(f"System command failed: {e}")
        return False

def type_text(text):
    try:
        pyautogui.write(text, interval=0.01)
        return True
    except Exception as e:
        print(f"Failed to type: {e}")
        return False

def press_key(key):
    try:
        pyautogui.press(key)
        return True
    except Exception as e:
        print(f"Failed to press {key}: {e}")
        return False

def web_search(query):
    query_url = f"https://www.google.com/search?q={query}"
    try:
        webbrowser.open(query_url)
        return True
    except Exception as e:
        print(f"Search failed: {e}")
        return False

def manual_web_search(query, site="google"):
    print(f"Executing search/open for: {query} on {site}")
    try:
        url = f"https://www.{site}.com"
        webbrowser.open(url)
        
        if query and len(query) > 1:
            time.sleep(4) # Wait for page load
            if site == "youtube":
                pyautogui.press('/') 
            else:
                pyautogui.press('tab') 
            
            time.sleep(0.5)
            pyperclip.copy(query)
            pyautogui.hotkey('ctrl', 'v')
            pyautogui.press('enter')
            
            # Auto-Play first result for YouTube
            if site == "youtube":
                time.sleep(3)
                pyautogui.press('tab')
                pyautogui.press('enter')
        return True
    except Exception as e:
        print(f"Launch failed: {e}")
        return False

def whatsapp_message(phone_no, message):
    import pyautogui
    import time
    import pygetwindow as gw
    import re
    from backend.computer_skills import open_application
    
    # Contact Mapping
    contacts = {
        "dadi": "+919142838965",
        "vikram": "+919142838965", # User said Vikram too
    }
    
    clean_phone = str(phone_no).lower().strip()
    if clean_phone in contacts:
        phone_no = contacts[clean_phone]
        print(f"Using saved contact for {clean_phone}: {phone_no}")

    print(f"Sending WhatsApp Desktop Message to: {phone_no}")
    try:
        # 0. Ensure WhatsApp is Focused
        try:
            win = gw.getWindowsWithTitle('WhatsApp')[0]
            win.activate()
            win.maximize()
        except:
            open_application("whatsapp")
            time.sleep(5)
            
        # 1. Search for contact/number
        pyautogui.press('esc')
        time.sleep(0.3)
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
        time.sleep(0.5)
        
        pyautogui.write(phone_no, interval=0.05)
        time.sleep(2)
        pyautogui.press('enter')
        time.sleep(1)
        
        # 2. Click Message Box (Using Master's Coordinate)
        # Master said: 1000, 976
        pyautogui.click(1000, 976) 
        time.sleep(0.5)
        
        # 3. Type Message and Send
        pyautogui.write(message, interval=0.02)
        pyautogui.press('enter')
        
        print(f"Desktop WhatsApp message sent to {phone_no}")
        return True
    except Exception as e:
        print(f"WhatsApp Desktop failed: {e}")
        return False



def whatsapp_send_file(phone_no, file_path):
    import pyautogui
    import time
    import pyperclip
    from backend.computer_skills import open_application, CANCEL_EVENT
    import subprocess
    
    print(f"Sending file {file_path} via COPY-PASTE method to {phone_no}")
    CANCEL_EVENT.clear()
    
    try:
        # 0. Copy file to clipboard using PowerShell (THE FAST WAY)
        abs_path = os.path.abspath(file_path)
        if not os.path.exists(abs_path):
            print(f"File not found: {abs_path}")
            return False
            
        cmd = f"powershell.exe -Command \"Set-Clipboard -Path '{abs_path}'\""
        subprocess.run(cmd, shell=True)
        time.sleep(0.5)

        # 1. Open WhatsApp and find contact
        import pywhatkit as kit
        kit.sendwhatmsg_instantly(phone_no, "Bhaiya, main file bhej raha hoon...", wait_time=8, tab_close=False)
        
        # Check interrupts during wait
        for _ in range(40):
            if CANCEL_EVENT.is_set(): return False
            time.sleep(0.1)
            
        # 2. Focus and Paste
        # WhatsApp should already be focused by pywhatkit, but let's be sure
        pyautogui.click(960, 540) # Click center to focus
        time.sleep(0.5)
        
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(1.5) # Wait for preview to load
        
        if CANCEL_EVENT.is_set(): return False
        
        pyautogui.press('enter')
        time.sleep(1)
        print("File sent successfully via copy-paste!")
        return True
    except Exception as e:
        print(f"Failed to send file: {e}")
        return False






def discord_call(contact):
    import pyautogui
    import time
    from backend.computer_skills import open_application
    
    print(f"Executing Discord Call for: {contact}")
    try:
        # 1. Open Discord
        open_application("discord")
        time.sleep(5) # Give it time to load
        
        # 2. Use Ctrl+K to search (Discord's Quick Switcher)
        pyautogui.hotkey('ctrl', 'k')
        time.sleep(1)
        pyautogui.write(contact, interval=0.1)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(2) # Wait for chat to load
        
        # 3. Click the Call Button at user-provided coordinates
        # Master said: 1364, 66
        pyautogui.click(1364, 66)
        print(f"Call initiated on Discord for {contact}")
        return True
    except Exception as e:
        print(f"Discord call failed: {e}")
        return False

def whatsapp_cut():

    import pyautogui
    import time
    from backend.ComputerVision import PerformVisionTask
    
    print("Executing: Vision-Augmented WhatsApp Cut")
    
    # 1. Try Vision FIRST (Most accurate)
    res = PerformVisionTask("Find and click the red 'end call' or 'hang up' button (it usually has a phone icon pointing down).", silent=True)
    
    if "Done" in res:
        print("Vision success: Call cut using AI detection.")
        return True
    
    # 2. Sequential fallback if vision fails
    print("Vision failed or element not found. Trying manual sequence provided by Master.")
    try:
        # Step A: Primary cut location
        pyautogui.moveTo(1374, 858, duration=0.3)
        pyautogui.click()
        time.sleep(1)
        
        # Step B: Fallback/Reset click
        pyautogui.moveTo(1800, 150, duration=0.3)
        pyautogui.click()
        time.sleep(0.5)
        
        # Step C: Final attempt
        pyautogui.moveTo(1374, 858, duration=0.3)
        pyautogui.click()
        return True
    except Exception as e:
        print(f"Manual Cut failed: {e}")
        return False



def manage_files(action, filename, content=""):
    import os
    import shutil
    import zipfile
    
    # Resolve Path (Handle shortcut names)
    user_path = os.path.expanduser("~")
    path_map = {
        "downloads": os.path.join(user_path, "Downloads"),
        "documents": os.path.join(user_path, "Documents"),
        "desktop": os.path.join(user_path, "Desktop"),
        "music": os.path.join(user_path, "Music"),
        "videos": os.path.join(user_path, "Videos")
    }
    
    # Check if filename contains a shortcut name
    final_path = filename
    for key, val in path_map.items():
        if key.lower() in filename.lower():
            # Use regex to replace whole word only to avoid accidental replacements
            import re
            final_path = re.sub(r'(?i)' + key, val.replace('\\', '\\\\'), filename)
            break
            
    # Always convert to absolute path to be sure
    final_path = os.path.abspath(final_path)
    print(f"Final Resolved Path: {final_path}")
    
    print(f"Managing File System: {action} on {final_path}")

    
    try:
        if action == "create_file":
            with open(final_path, "w") as f:
                f.write(content)
            return True
        elif action == "create_folder":
            if not os.path.exists(final_path):
                os.makedirs(final_path)
            return True
        elif action == "zip":
            # Create a zip of the file/folder
            zip_name = final_path + ".zip"
            if os.path.isdir(final_path):
                shutil.make_archive(final_path, 'zip', final_path)
            else:
                with zipfile.ZipFile(zip_name, 'w') as zipf:
                    zipf.write(final_path, os.path.basename(final_path))
            print(f"Zip created: {zip_name}")
            return True
        elif action == "delete":
            if os.path.exists(final_path):
                if os.path.isdir(final_path):
                    shutil.rmtree(final_path)
                else:
                    os.remove(final_path)
            return True
        return False
    except Exception as e:
        print(f"File System Error: {e}")
        return False


def system_power(action):
    import os
    print(f"System action: {action}")
    if action == "shutdown":
        os.system("shutdown /s /t 10")
    elif action == "restart":
        os.system("shutdown /r /t 10")
    elif action == "sleep":
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    return True

def execute_tool(tool_info):
    tool = tool_info.get("tool", "none")
    
    if tool == "open_app":
        return open_application(tool_info.get("app_name", ""))
    elif tool == "manual_search":
        return manual_web_search(tool_info.get("query", ""), site=tool_info.get("site", "google"))
    elif tool == "whatsapp":
        return whatsapp_message(tool_info.get("phone_no", ""), tool_info.get("message", ""))
    elif tool == "whatsapp_file":
        return whatsapp_send_file(tool_info.get("phone_no", ""), tool_info.get("file_path", ""))
    elif tool == "discord_call":
        return discord_call(tool_info.get("contact_name", ""))
    elif tool == "whatsapp_cut":


        return whatsapp_cut()
    elif tool == "file_system":

        return manage_files(tool_info.get("action", ""), tool_info.get("filename", ""), tool_info.get("content", ""))
    elif tool == "power":
        return system_power(tool_info.get("action", ""))
    elif tool == "type_text":
        return type_text(tool_info.get("text", ""))
    elif tool == "press_key":
        return press_key(tool_info.get("key", "enter"))
    elif tool == "stop":
        stop_all_tasks()
        return True
    
    return False

