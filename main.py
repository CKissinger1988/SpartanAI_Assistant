import sys
import os
import threading
import argparse

# Add src to python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from backend.agent_loop import AgentCore

def start_agent_backend(agent_core):
    """Starts the backend agent processing loop in a separate thread."""
    agent_core.run()

def main():
    parser = argparse.ArgumentParser(description="SpartanAI Assistant")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode using Rich and Prompt-Toolkit")
    args = parser.parse_args()

    # Initialize the core agent
    agent_core = AgentCore()
    
    # Start the backend in a separate thread so it doesn't block the UI
    backend_thread = threading.Thread(target=start_agent_backend, args=(agent_core,), daemon=True)
    backend_thread.start()

    if args.cli:
        from frontend.cli_widget import SpartanCLI
        cli = SpartanCLI(agent_core)
        cli.run()
    else:
        from PyQt6.QtWidgets import QApplication
        from frontend.widget import SpartanWidget
        
        # Initialize the PyQt Application
        app = QApplication(sys.path)
        
        # Create the main widget
        widget = SpartanWidget(agent_core)
        widget.show()
        
        # Connect global hotkey (e.g., Win+Space) using keyboard module
        try:
            import keyboard
            keyboard.add_hotkey('win+space', widget.toggle_visibility)
        except Exception as e:
            print(f"Warning: Could not register global hotkey: {e}")

        sys.exit(app.exec())

if __name__ == "__main__":
    main()
