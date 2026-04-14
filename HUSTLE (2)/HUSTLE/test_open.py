from backend.computer_skills import open_application
import time

print("Testing Notepad opening...")
success = open_application("notepad")
if success:
    print("SUCCESS: Notepad should be open.")
else:
    print("FAILED: Notepad did not open.")
