import sys
import time
import threading
import random
import pyperclip
import pyautogui
import keyboard

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QTextEdit, QHBoxLayout
)
from PyQt5.QtCore import Qt, QMimeData, QTimer
from PyQt5.QtGui import QFont, QDrag

lines = []

# ================= STARTUP NOTIFICATION =================
class ControlNotification(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("""
            background-color: rgba(0,0,0,200);
            color: white;
            border-radius: 12px;
            padding: 12px;
        """)

        layout = QVBoxLayout(self)

        label = QLabel(
            "Controls:\n"
            "F2 → Human Typing\n"
            "F8 → Instant Paste\n"
            "→ Next Line | ← Previous Line"
        )
        label.setFont(QFont("Arial", 12))
        layout.addWidget(label)

        self.adjustSize()
        self.move_top_right()

        # Auto close after 4 seconds
        QTimer.singleShot(4000, self.close)
        self.show()

    def move_top_right(self):
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.width() - 20, 20)

# ================= STARTUP INPUT WINDOW =================
class TextInputWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Paste Content")
        self.setFixedSize(520, 420)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)

        layout = QVBoxLayout(self)

        self.editor = QTextEdit()
        self.editor.setPlaceholderText(
            "Paste your Agentic AI lines here...\nEach line = one step"
        )

        submit = QPushButton("Submit & Start")
        submit.clicked.connect(self.save_and_start)

        layout.addWidget(self.editor)
        layout.addWidget(submit)

    def save_and_start(self):
        global lines
        content = self.editor.toPlainText()

        with open("agentic_ai.txt", "w", encoding="utf-8") as f:
            f.write(content)

        lines = [l.strip() for l in content.split("\n") if l.strip()]
        self.close()
        start_overlay()

# ================= DRAGGABLE LABEL =================
class DraggableLabel(QLabel):
    def __init__(self, overlay):
        super().__init__(overlay)
        self.overlay = overlay

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(lines[self.overlay.index])
            drag.setMimeData(mime)
            drag.exec_(Qt.CopyAction)

            pyperclip.copy(lines[self.overlay.index])
            time.sleep(0.03)
            pyautogui.hotkey("ctrl", "v")
            self.overlay.move_next()

# ================= MAIN OVERLAY =================
class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.index = 0
        self.minimized = False

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 20)

        top_bar = QHBoxLayout()
        top_bar.addStretch()

        self.min_btn = QPushButton("—")
        self.min_btn.setFixedSize(40, 24)
        self.min_btn.clicked.connect(self.toggle_minimize)
        self.min_btn.setStyleSheet("background:#222;color:white;border-radius:5px;")

        top_bar.addWidget(self.min_btn)
        main_layout.addLayout(top_bar)

        self.label = DraggableLabel(self)
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        self.label.setFont(QFont("Arial", 26, QFont.Bold))
        self.label.setStyleSheet("""
            QLabel {
                color: #00ff66;
                background-color: rgba(0,0,0,170);
                padding: 20px 30px 30px 30px;
                border-radius: 16px;
            }
        """)

        main_layout.addWidget(self.label, alignment=Qt.AlignTop)

        self.normal_height = 280
        self.resize(1600, self.normal_height)
        self.move_to_second_screen()
        self.update_text()
        self.show()

        # Show control notification
        self.notification = ControlNotification()

    def move_to_second_screen(self):
        screens = QApplication.screens()
        if len(screens) > 1:
            geo = screens[1].geometry()
            self.move(geo.x() + 100, geo.y() + 40)
        else:
            self.move(100, 100)

    def update_text(self):
        if lines:
            self.label.setText(lines[self.index])

    def move_next(self):
        if self.index < len(lines) - 1:
            self.index += 1
            self.update_text()

    def move_prev(self):
        if self.index > 0:
            self.index -= 1
            self.update_text()

    def toggle_minimize(self):
        if not self.minimized:
            self.label.hide()
            self.resize(420, 42)
            self.min_btn.setText("▢")
            self.minimized = True
        else:
            self.label.show()
            self.resize(1600, self.normal_height)
            self.min_btn.setText("—")
            self.minimized = False

overlay = None

# ================= ACTIONS =================
def paste_and_next():
    pyperclip.copy(lines[overlay.index])
    time.sleep(0.03)
    pyautogui.hotkey("ctrl", "v")
    overlay.move_next()

def type_like_human_and_next():
    text = lines[overlay.index]

    for char in text:
        pyautogui.write(char)
        if char in ['.', ',', '!', '?']:
            time.sleep(random.uniform(0.05, 0.12))
        elif char == ' ':
            time.sleep(random.uniform(0.01, 0.03))
        else:
            time.sleep(random.uniform(0.005, 0.02))

    overlay.move_next()

def next_line():
    overlay.move_next()

def prev_line():
    overlay.move_prev()

def hotkey_listener():
    keyboard.add_hotkey("F8", paste_and_next)
    keyboard.add_hotkey("F2", type_like_human_and_next)
    keyboard.add_hotkey("right", next_line)
    keyboard.add_hotkey("left", prev_line)
    keyboard.wait()

def start_overlay():
    global overlay
    overlay = Overlay()
    threading.Thread(target=hotkey_listener, daemon=True).start()

# ================= APP START =================
app = QApplication(sys.argv)
input_window = TextInputWindow()
input_window.show()
sys.exit(app.exec_())
