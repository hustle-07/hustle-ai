import sys
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import threading
import time
import math
import random
from dotenv import load_dotenv
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QDesktopWidget, QFrame
from PyQt5.QtGui import QColor, QFont, QPixmap, QPainter, QRadialGradient, QPen, QBrush, QConicalGradient
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject, QRect, QPoint, QEasingCurve, QPropertyAnimation
import pygame
import json
import re

# Import backend components
from backend.SpeechToText import SpeechToText
from backend.Chatbot import ChatBot
from backend.TextToSpeech import TextToSpeech
from backend.Automation import SystemCommand, TypeText, PressKey
from backend.RealtimeSearchEngine import OpenURL
from backend.ComputerVision import PerformVisionTask
from backend.computer_skills import open_application, manual_web_search, whatsapp_message, whatsapp_cut, manage_files, system_power, whatsapp_send_file, discord_call



from backend.app import app as flask_app

def Log(message):
    data_dir = os.path.join(os.path.dirname(__file__), "Data")
    if not os.path.exists(data_dir): os.makedirs(data_dir)
    log_path = os.path.join(data_dir, "hustle_log.txt")
    with open(log_path, "a") as f:
        f.write(f"[{time.ctime()}] {message}\n")

class FlaskWorker(QObject):
    def run(self):
        Log("HUSTLE Mobile Bridge Started on port 5000.")
        # Run Flask without reloader to avoid issues in threads
        try:
            flask_app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        except Exception as e:
            Log(f"Flask Error: {e}")


class AssistantWorker(QObject):
    state_changed = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        load_dotenv()
        
    def run(self):
        Log("HUSTLE Assistant Thread Started.")
        self.state_changed.emit("idle")
        # Initialize mixer early to avoid thread issues
        try:
            pygame.mixer.init()
        except:
            pass
        # TextToSpeech("Pranam Bhaiya! System standby par hai, bas 'Krishna' boliye aur main hazir hoon.")

        while True:
            try:
                # 1. WAIT FOR WAKE WORD (STANDBY)
                self.state_changed.emit("idle") 
                Log("HUSTLE is in STANDBY. Say WORD to wake me up.")
                
                # 1. STANDBY: Wait for 'Krishna' (No timeout, wait until spoken)
                initial_query = SpeechToText(timeout=None, target="KRISHNA") 
                
                # Check for "Krishna" or common mis-recognitions
                wake_variants = ["krishna", "krishnaa", "krisna", "trishna", "christina", "krsna"]
                if not any(variant in initial_query for variant in wake_variants):
                    if initial_query:
                        print(f"[IGNORED] --> I heard '{initial_query}', but I'm waiting for 'Krishna'.")
                    continue
                
                # Extract any command that might have been said with the wake word
                # e.g., "Krishna, what's the weather?"
                initial_command = initial_query.replace("krishna", "").strip()
                
                # 2. CONVERSATION SESSION (20s Persistence)
                last_interaction_time = time.time()
                is_first_interaction = True
                
                while (time.time() - last_interaction_time) < 20:
                    self.state_changed.emit("listening") 
                    Log(f"Session Active: {int(20 - (time.time() - last_interaction_time))}s left until standby.")
                    
                    if is_first_interaction and initial_command:
                        query = initial_command
                        is_first_interaction = False
                    else:
                        # ACTIVE SESSION: Wait for 5 seconds for a follow-up query
                        query = SpeechToText(timeout=5, target="COMMAND")
                        is_first_interaction = False
                    
                    if not query:
                        # If silence, just keep checking timer
                        time.sleep(0.1)
                        continue
                    
                    # Update timer as user is talking
                    last_interaction_time = time.time()
                    
                    # 1. SEND EVERYTHING TO AI BRAIN
                    self.state_changed.emit("active")
                    ai_response_raw = ChatBot(query)
                    
                    try:
                        clean_json = ai_response_raw.strip()
                        if clean_json.startswith("```json"): clean_json = clean_json[7:]
                        if clean_json.endswith("```"): clean_json = clean_json[:-3]
                        ai_data = json.loads(clean_json)
                    except Exception as e:
                        Log(f"Brain Error: {e}")
                        ai_data = {"tool": "none", "response": ai_response_raw}

                    # 2. PLANNING PHASE (If big task)
                    if ai_data.get("is_big_task"):
                        self.state_changed.emit("planning")
                        Log("ENTERING PLANNING MODE (4s)...")
                        TextToSpeech("Theek hai Bhaiya, thoda waqt dijiye, main steps plan kar raha hoon.")
                        time.sleep(4)
                        Log("PLANNING COMPLETE. EXECUTING...")

                        TextToSpeech("Planning poori ho gayi. Kaam shuru kar raha hoon.")

                    # 3. SPEAK AND LOG (NON-BLOCKING)
                    
                    verbal_reply = ai_data.get("response", "Theek hai Bhaiya!")
                    Log(f"HUSTLE: {verbal_reply}")
                    TextToSpeech(verbal_reply)


                    # 3. EXECUTE TOOLS (ASYNC for responsiveness)
                    tool = ai_data.get("tool", "none")
                    app_to_open = ai_data.get("app_name", "")
                    
                    if tool == "stop":
                        from backend.computer_skills import stop_all_tasks
                        stop_all_tasks()
                        TextToSpeech("Theek hai Bhaiya, kaam rok raha hoon.")
                    elif tool != "none":
                        Log(f"ACTION TRIGGERED (Async): tool={tool}, app={app_to_open}")
                        print(f"[ACTION] --> tool={tool}, app={app_to_open}")
                        
                        self.is_working = True
                        self.state_changed.emit("active") # Keep active while working

                        # Background Execution
                        def run_tool():
                            try:
                                if tool == "open_app":
                                    open_application(ai_data.get("app_name", ""))
                                elif tool == "manual_search":
                                    manual_web_search(ai_data.get("query", ""), site=ai_data.get("site", "google"))
                                elif tool == "whatsapp":
                                    success = whatsapp_message(ai_data.get("phone_no", ""), ai_data.get("message", ""))
                                    if not success:
                                        TextToSpeech("Maaf kijiye Bhaiya, WhatsApp message nahi ja paya.")
                                elif tool == "whatsapp_file":
                                    whatsapp_send_file(ai_data.get("phone_no", ""), ai_data.get("file_path", ""))
                                elif tool == "whatsapp_cut":
                                    whatsapp_cut()
                                elif tool == "file_system":
                                    manage_files(ai_data.get("action", ""), ai_data.get("filename", ""), ai_data.get("content", ""))
                                elif tool == "power":
                                    system_power(ai_data.get("action", ""))
                                elif tool == "discord_call":
                                    discord_call(ai_data.get("contact_name", ""))
                                elif tool == "vision":

                                    PerformVisionTask(ai_data.get("vision_query", query))
                                elif tool == "whatsapp_call":
                                    import pyautogui
                                    import pygetwindow as gw
                                    contact = ai_data.get("contact_name", "")
                                    call_type = ai_data.get("call_type", "voice")
                                    
                                    Log(f"Executing Magic-Key Call for: {contact}")
                                    
                                    # 0. Ensure WhatsApp is Focused
                                    try:
                                        win = gw.getWindowsWithTitle('WhatsApp')[0]
                                        win.activate()
                                        win.maximize()
                                    except:
                                        open_application("whatsapp")
                                    time.sleep(2)
                                    
                                    # 1. Search for contact (Keyboard-Only Method)
                                    Log(f"Searching for: {contact}")
                                    pyautogui.press('esc')
                                    time.sleep(0.5)
                                    pyautogui.hotkey('ctrl', 'f')
                                    time.sleep(0.5)
                                    pyautogui.hotkey('ctrl', 'a')
                                    pyautogui.press('backspace')
                                    time.sleep(0.5)
                                    pyautogui.write(contact, interval=0.1)
                                    time.sleep(2) 
                                    pyautogui.press('enter') 
                                    time.sleep(2) 

                                    # 2. TRIGGER MAGIC KEY
                                    if call_type == "video":
                                        pyautogui.press('f2')
                                    else:
                                        pyautogui.press('f1')
                                    
                                    # 3. VERIFICATION (Optional)
                                    Log(f"Verification: Waiting for {call_type} call window...")
                                    time.sleep(5)
                                    if "Call" in [w.title for w in gw.getWindowsWithTitle('WhatsApp')]:
                                        Log(f"SUCCESS: {call_type} call window detected.")
                                    else:
                                        Log(f"ERROR: Call process started, but window focus uncertain.")
                            finally:
                                time.sleep(1) # Extra buffer
                                self.is_working = False
                                
                        threading.Thread(target=run_tool, daemon=True).start()
                        
                    # 4. Wait for task to finish if it's a "Busy" work
                    while getattr(self, "is_working", False):
                        time.sleep(0.5)
                    
                    # RESET TIMER ONLY AFTER COMPLETION
                    last_interaction_time = time.time()
                    time.sleep(0.1)

                Log("Ready for standby...")
                # TextToSpeech("Ok Bhaiya, standby par ja raha hoon. Bulana ho to 'Krishna' bol dena!")
                
            except Exception as e:
                Log(f"CRITICAL ERROR in Worker: {e}")
                time.sleep(1)

class JarvisCore(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(400, 400)
        self.angle = 0
        self.inner_angle = 360
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(20)
        self.state = "idle"
        self.pulse = 0
        self.pulse_dir = 1

    def set_state(self, state):
        self.state = state

    def animate(self):
        try:
            if self.state == "listening":
                self.angle += 8
                self.inner_angle -= 12
            elif self.state == "active":
                self.angle += 4
                self.inner_angle -= 6
            elif self.state == "planning":
                self.angle += 15
                self.inner_angle -= 20
            else:
                self.angle += 1
                self.inner_angle -= 1
            
            # Pulse effect
            self.pulse += self.pulse_dir * 2
            if self.pulse >= 50 or self.pulse <= 0:
                self.pulse_dir *= -1
                
            self.update()
        except:
            pass


    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        center = self.rect().center()
        
        # Determine Color Based on State
        if self.state == "listening":
            color = QColor(255, 0, 85, 200) # Hot Pink/Red
        elif self.state == "active":
            color = QColor(0, 255, 136, 200) # Neon Green
        elif self.state == "planning":
            color = QColor(255, 215, 0, 230) # Gold/Amber
        else:
            color = QColor(0, 229, 255, 180) # Cyan

        # 1. Outer Rotating Arcs
        pen = QPen(color, 3)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        
        # Draw 3 arcs
        for i in range(3):
            painter.drawArc(QRect(50, 50, 300, 300), (self.angle + i*120) * 16, 60 * 16)

        # 2. Inner Counter-Rotating Arcs
        pen.setWidth(2)
        pen.setColor(QColor(color.red(), color.green(), color.blue(), 100))
        painter.setPen(pen)
        for i in range(4):
            painter.drawArc(QRect(80, 80, 240, 240), (self.inner_angle + i*90) * 16, 40 * 16)

        # 3. Central Glow Core
        core_rect = QRect(140, 140, 120, 120)
        gradient = QRadialGradient(center, 60 + (self.pulse / 5))
        gradient.setColorAt(0, QColor(color.red(), color.green(), color.blue(), 255))
        gradient.setColorAt(0.5, QColor(color.red(), color.green(), color.blue(), 150))
        gradient.setColorAt(1, QColor(0, 0, 0, 0))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(core_rect)

        # 4. Binary Ring Simulation (static dashes)
        pen.setColor(QColor(color.red(), color.green(), color.blue(), 50))
        pen.setStyle(Qt.DashLine)
        painter.setPen(pen)
        painter.drawEllipse(QRect(110, 110, 180, 180))

class HustleDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("HUSTLE AI | JARVIS ARCH")
        self.setFixedSize(900, 600)
        self.setStyleSheet("background-color: #030303;")
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.center_on_screen()
        self.init_ui()
        
        # Start Assistant
        self.worker = AssistantWorker()
        self.thread = threading.Thread(target=self.worker.run, daemon=True)
        self.worker.state_changed.connect(self.update_status_ui)
        self.thread.start()

        # Start Flask Mobile Bridge
        self.flask_worker = FlaskWorker()
        self.flask_thread = threading.Thread(target=self.flask_worker.run, daemon=True)
        self.flask_thread.start()

    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Container Frame with rounded corners and border
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: rgba(10, 10, 15, 230);
                border: 2px solid #00e5ff;
                border-radius: 20px;
            }
        """)
        container_layout = QVBoxLayout(container)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("HUSTLE OS v2.0")
        title.setStyleSheet("color: #00e5ff; font-family: 'Segoe UI Light'; font-size: 14px; letter-spacing: 5px; border: none; background: transparent;")
        header.addWidget(title)
        header.addStretch()
        
        close_btn = QLabel("×")
        close_btn.setStyleSheet("color: #00e5ff; font-size: 24px; font-weight: bold; border: none; background: transparent;")
        close_btn.mousePressEvent = lambda e: QApplication.instance().quit()
        header.addWidget(close_btn)
        container_layout.addLayout(header)

        # Central JARVIS Core
        self.core = JarvisCore(self)
        center_layout = QHBoxLayout()
        center_layout.addWidget(self.core)
        container_layout.addLayout(center_layout)

        # Bottom Status Zone
        self.status_label = QLabel("SYSTEM STANDBY")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            color: #00e5ff; 
            font-family: 'Consolas'; 
            font-size: 18px; 
            letter-spacing: 10px; 
            padding: 15px;
            border: none;
            background: transparent;
        """)
        container_layout.addWidget(self.status_label)

        # Decorative Metrics
        metrics = QLabel("MEMORY: OPTIMAL | LINK: SECURE | CORE: STABLE")
        metrics.setAlignment(Qt.AlignCenter)
        metrics.setStyleSheet("color: rgba(0, 229, 255, 0.4); font-size: 10px; spacing: 20px; border: none; background: transparent;")
        container_layout.addWidget(metrics)
        container_layout.addSpacing(20)

        main_layout.addWidget(container)
        self.setLayout(main_layout)

    def center_on_screen(self):
        qr = self.frameGeometry()
        cp = QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def update_status_ui(self, state):
        self.core.set_state(state)
        if state == "listening":
            self.status_label.setText("LISTENING...")
            self.status_label.setStyleSheet("color: #ff0055; font-family: 'Consolas'; font-size: 18px; letter-spacing: 10px; border: none; background: transparent;")
        elif state == "active":
            self.status_label.setText("PROCESSING...")
            self.status_label.setStyleSheet("color: #00ff88; font-family: 'Consolas'; font-size: 18px; letter-spacing: 10px; border: none; background: transparent;")
        elif state == "planning":
            self.status_label.setText("PLANNING TASK...")
            self.status_label.setStyleSheet("color: #ffd700; font-family: 'Consolas'; font-size: 18px; letter-spacing: 10px; border: none; background: transparent;")
        else:
            self.status_label.setText("SYSTEM STANDBY")
            self.status_label.setStyleSheet("color: #00e5ff; font-family: 'Consolas'; font-size: 18px; letter-spacing: 10px; border: none; background: transparent;")

    # Drag window functionality
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    dashboard = HustleDashboard()
    dashboard.show()
    sys.exit(app.exec_())
