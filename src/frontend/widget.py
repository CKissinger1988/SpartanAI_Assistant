import sys
import threading
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPalette

class SpartanWidget(QWidget):
    # Signals for thread-safe UI updates
    append_message_signal = pyqtSignal(str, str)
    set_input_text_signal = pyqtSignal(str)

    def __init__(self, agent_core):
        super().__init__()
        self.agent_core = agent_core
        
        # Connect signals
        self.append_message_signal.connect(self._append_message_safe)
        self.set_input_text_signal.connect(self._set_input_text_safe)
        
        self.init_ui()
        
    def init_ui(self):
        # Make the window frameless and always on top
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Sizing and positioning (Centered, terminal-like)
        self.resize(800, 500)
        self.center_on_screen()
        
        # Main layout
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: rgba(30, 30, 30, 220);
                color: #00FF00;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 14pt;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        
        # Input area layout
        input_layout = QHBoxLayout()
        
        self.input_field = QLineEdit()
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: rgba(20, 20, 20, 240);
                color: #FFFFFF;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 14pt;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        self.input_field.setPlaceholderText("Ask SpartanAI...")
        self.input_field.returnPressed.connect(self.handle_input)
        
        # Mic Button
        self.mic_button = QPushButton("🎤")
        self.mic_button.setFixedSize(40, 40)
        self.mic_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(50, 50, 50, 240);
                color: #FFFFFF;
                font-size: 16pt;
                border: 1px solid #555;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: rgba(70, 70, 70, 240);
            }
        """)
        self.mic_button.clicked.connect(self.handle_voice_input)
        
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.mic_button)
        
        layout.addWidget(self.chat_display)
        layout.addLayout(input_layout)
        
        self.setLayout(layout)
        
        # Initial greeting
        self.append_message("System", "SpartanAI Initialized. Awaiting input...")

    def center_on_screen(self):
        # A simple centering approach
        screen = self.screen().geometry()
        size = self.geometry()
        self.move((screen.width() - size.width()) // 2, (screen.height() - size.height()) // 2)

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()
            self.input_field.setFocus()

    def append_message(self, sender, message):
        self.append_message_signal.emit(sender, message)

    def _append_message_safe(self, sender, message):
        color = "#00FF00" if sender == "System" else "#00BFFF" if sender == "SpartanAI" else "#FFFFFF"
        formatted_message = f'<span style="color:{color};"><b>{sender}:</b> {message}</span>'
        self.chat_display.append(formatted_message)

    def _set_input_text_safe(self, text):
        self.input_field.setText(text)
        if text:
            self.handle_input()

    def _process_in_background(self, text):
        response = self.agent_core.process_input(text)
        self.append_message("SpartanAI", response)

    def handle_input(self):
        user_text = self.input_field.text().strip()
        if user_text:
            self.append_message("User", user_text)
            self.input_field.clear()
            
            # Send to backend in a thread to not freeze UI
            threading.Thread(target=self._process_in_background, args=(user_text,), daemon=True).start()

    def _listen_background(self):
        self.append_message("System", "Listening...")
        text = self.agent_core.voice_manager.listen()
        if text:
            self.set_input_text_signal.emit(text)
        else:
            self.append_message("System", "No speech detected.")

    def handle_voice_input(self):
        if hasattr(self.agent_core, 'voice_manager') and self.agent_core.voice_manager:
            threading.Thread(target=self._listen_background, daemon=True).start()
        else:
            self.append_message("System", "Voice manager not initialized.")

