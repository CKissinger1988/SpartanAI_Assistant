from langchain.tools import tool
import pyautogui
import time

try:
    from pywinauto.application import Application
except ImportError:
    pass

@tool
def press_keys(keys: str) -> str:
    """Presses a sequence of keys on the keyboard. 
    Format: comma-separated keys like 'ctrl,c', 'enter', 'a,b,c'.
    For writing text, use type_text tool instead."""
    try:
        key_list = [k.strip() for k in keys.split(',')]
        pyautogui.hotkey(*key_list)
        return f"Successfully pressed: {keys}"
    except Exception as e:
        return f"Error pressing keys: {str(e)}"

@tool
def type_text(text: str) -> str:
    """Types the given text as if entered via keyboard."""
    try:
        pyautogui.write(text, interval=0.01)
        return "Text typed successfully."
    except Exception as e:
        return f"Error typing text: {str(e)}"

@tool
def click_screen(x: int, y: int) -> str:
    """Clicks the mouse at the specified screen coordinates (x, y)."""
    try:
        pyautogui.click(x=x, y=y)
        return f"Clicked at ({x}, {y})."
    except Exception as e:
        return f"Error clicking: {str(e)}"

@tool
def control_win32_app(app_path_or_title: str, action: str, control_identifier: str = "") -> str:
    """Control a native Windows application using UI Automation (pywinauto).
    Actions: 'connect', 'start', 'click_control', 'type_keys'."""
    try:
        if action == "start":
            app = Application(backend="uia").start(app_path_or_title)
            return f"Started app {app_path_or_title}"
        elif action == "connect":
            app = Application(backend="uia").connect(title_re=f".*{app_path_or_title}.*")
            return f"Connected to app {app_path_or_title}"
        else:
            return f"Action {action} requires an active app session. Please refine."
    except Exception as e:
        return f"Error in win32 app control: {str(e)}"

def get_automation_tools():
    return [press_keys, type_text, click_screen, control_win32_app]
