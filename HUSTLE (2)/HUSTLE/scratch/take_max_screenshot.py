import pyautogui
import time
import pygetwindow as gw

try:
    win = gw.getWindowsWithTitle('WhatsApp')[0]
    win.maximize()
    win.activate()
    time.sleep(2)
    screenshot = pyautogui.screenshot()
    screenshot.save('Data/coord_check_max.png')
    print(f"Screenshot saved. Size: {screenshot.size}")
except Exception as e:
    print(f"Error: {e}")
