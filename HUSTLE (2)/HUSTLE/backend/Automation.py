import os
from AppOpener import open as open_app_cmd, close as close_app_cmd
import pyautogui
import time

def OpenApp(app_name):
    print(f"Opening {app_name}...")
    try:
        open_app_cmd(app_name, match_closest=True)
        return True
    except Exception as e:
        print(f"Failed to open '{app_name}': {e}")
        return False

def CloseApp(app_name):
    print(f"Closing {app_name}...")
    try:
        close_app_cmd(app_name, match_closest=True)
        return True
    except Exception as e:
        print(f"Failed to close '{app_name}': {e}")
        return False

def SystemCommand(command):
    command = command.lower()
    print(f"Executing System Command: {command}")
    try:
        if 'volume up' in command or 'increase volume' in command:
            # Use pyautogui as fallback but try to be precise
            for _ in range(5):
                pyautogui.press("volumeup")
        elif 'volume down' in command or 'decrease volume' in command:
            for _ in range(5):
                pyautogui.press("volumedown")
        elif 'mute' in command:
            pyautogui.press("volumemute")
        elif 'lock' in command:
            print("Attempting to Lock Workstation...")
            import ctypes
            try:
                ctypes.windll.user32.LockWorkStation()
            except Exception:
                os.system("rundll32.exe user32.dll,LockWorkStation")
        elif 'sleep' in command:
            os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        elif 'shutdown' in command:
            os.system("shutdown /s /t 1")
        elif 'restart' in command:
            os.system("shutdown /r /t 1")
        else:
            print(f"Command '{command}' not recognized.")
            return False
        return True
    except Exception as e:
        print(f"Failed command: {e}")
        return False

def GetTime():
    from datetime import datetime
    now = datetime.now()
    return now.strftime("%H:%M")

def GetDate():
    from datetime import datetime
    now = datetime.now()
    return now.strftime("%A, %d %B %Y")

def TypeText(text):
    pyautogui.write(text, interval=0.01)

def PressKey(key):
    pyautogui.press(key)
