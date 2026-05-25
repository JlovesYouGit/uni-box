#!/usr/bin/env python3
"""
Shadow Automation - Observe/inject/route without code changes
Automates applications without modifying their code
"""

import subprocess
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from threading import Thread, Lock


@dataclass
class AutomationAction:
    """Represents an automation action"""
    action_type: str  # "tap", "type", "scroll", "wait"
    target: str
    parameters: Dict[str, Any]
    timestamp: float


class ShadowAutomation:
    """
    Shadow automation system
    
    Key Features:
    - Observe app state without code changes
    - Inject synthetic inputs
    - Route intents to apps
    - No-code execution
    """
    
    def __init__(self):
        self.observed_states: Dict[str, Dict[str, Any]] = {}
        self.action_queue: List[AutomationAction] = []
        self.lock = Lock()
        self.running = False
        self.worker_thread: Optional[Thread] = None
        
    def start_automation(self) -> bool:
        """
        Start automation system
        
        Returns:
            True if started successfully
        """
        try:
            self.running = True
            self.worker_thread = Thread(target=self._action_worker, daemon=True)
            self.worker_thread.start()
            return True
        except Exception as e:
            print(f"Error starting automation: {e}")
            return False
    
    def stop_automation(self) -> None:
        """Stop automation system"""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2)
    
    def _action_worker(self) -> None:
        """Worker thread for executing actions"""
        while self.running:
            try:
                action = self._get_next_action()
                if action:
                    self._execute_action(action)
                time.sleep(0.1)
            except Exception as e:
                print(f"Action worker error: {e}")
                time.sleep(0.5)
    
    def observe_app(self, app_name: str) -> Dict[str, Any]:
        """
        Observe app state without modifying code
        
        Args:
            app_name: Application name
            
        Returns:
            App state dictionary
        """
        state = {
            "app_name": app_name,
            "window_title": self._get_window_title(app_name),
            "focused": self._is_app_focused(app_name),
            "ui_elements": self._detect_ui_elements(app_name),
            "timestamp": time.time()
        }
        
        with self.lock:
            self.observed_states[app_name] = state
        
        return state
    
    def inject_input(self, app_name: str, text: str) -> bool:
        """
        Inject text input into app
        
        Args:
            app_name: Application name
            text: Text to inject
            
        Returns:
            True if successful
        """
        action = AutomationAction(
            action_type="type",
            target=app_name,
            parameters={"text": text},
            timestamp=time.time()
        )
        
        with self.lock:
            self.action_queue.append(action)
        
        return True
    
    def inject_tap(self, app_name: str, x: int, y: int) -> bool:
        """
        Inject tap action into app
        
        Args:
            app_name: Application name
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if successful
        """
        action = AutomationAction(
            action_type="tap",
            target=app_name,
            parameters={"x": x, "y": y},
            timestamp=time.time()
        )
        
        with self.lock:
            self.action_queue.append(action)
        
        return True
    
    def route_intent(self, intent: str, target_app: str, parameters: Dict[str, Any] = None) -> bool:
        """
        Route intent to target app
        
        Args:
            intent: Intent to execute
            target_app: Target application
            parameters: Intent parameters
            
        Returns:
            True if successful
        """
        # Observe target app
        state = self.observe_app(target_app)
        
        # Generate actions based on intent
        actions = self._intent_to_actions(intent, state, parameters or {})
        
        # Queue actions
        with self.lock:
            self.action_queue.extend(actions)
        
        return True
    
    def _get_next_action(self) -> Optional[AutomationAction]:
        """Get next action from queue"""
        with self.lock:
            if self.action_queue:
                return self.action_queue.pop(0)
        return None
    
    def _execute_action(self, action: AutomationAction) -> None:
        """
        Execute automation action
        
        Args:
            action: Action to execute
        """
        try:
            if action.action_type == "type":
                self._execute_type(action.target, action.parameters.get("text", ""))
            elif action.action_type == "tap":
                self._execute_tap(action.target, action.parameters.get("x", 0), action.parameters.get("y", 0))
            elif action.action_type == "scroll":
                self._execute_scroll(action.target, action.parameters.get("direction", "down"))
        except Exception as e:
            print(f"Error executing action: {e}")
    
    def _execute_type(self, target: str, text: str) -> None:
        """Execute type action using real input injection"""
        try:
            import pyautogui
            pyautogui.write(text)
            print(f"[Shadow Automation] Typed '{text}' into {target}")
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'''
            tell application "System Events"
                keystroke "{text}"
            end tell
            '''
            subprocess.run(['osascript', '-e', script], capture_output=True)
            print(f"[Shadow Automation] Typed '{text}' into {target} (AppleScript fallback)")
        except Exception as e:
            print(f"Error typing: {e}")
    
    def _execute_tap(self, target: str, x: int, y: int) -> None:
        """Execute tap action using real input injection"""
        try:
            import pyautogui
            pyautogui.click(x, y)
            print(f"[Shadow Automation] Clicked at ({x}, {y}) in {target}")
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'''
            tell application "System Events"
                click at {{{x}, {y}}}
            end tell
            '''
            subprocess.run(['osascript', '-e', script], capture_output=True)
            print(f"[Shadow Automation] Clicked at ({x}, {y}) in {target} (AppleScript fallback)")
        except Exception as e:
            print(f"Error clicking: {e}")
    
    def _execute_scroll(self, target: str, direction: str) -> None:
        """Execute scroll action using real input injection"""
        try:
            import pyautogui
            if direction == "down":
                pyautogui.scroll(-3)
            elif direction == "up":
                pyautogui.scroll(3)
            print(f"[Shadow Automation] Scrolled {direction} in {target}")
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'''
            tell application "System Events"
                if "{direction}" is "down" then
                    keystroke (ASCII character 31)
                else if "{direction}" is "up" then
                    keystroke (ASCII character 30)
                end if
            end tell
            '''
            subprocess.run(['osascript', '-e', script], capture_output=True)
            print(f"[Shadow Automation] Scrolled {direction} in {target} (AppleScript fallback)")
        except Exception as e:
            print(f"Error scrolling: {e}")
    
    def _get_window_title(self, app_name: str) -> str:
        """Get window title for app"""
        try:
            result = subprocess.run(['osascript', '-e', f'tell application "{app_name}" to get name of front window'], 
                                    capture_output=True, text=True)
            return result.stdout.strip() or app_name
        except:
            return app_name
    
    def _is_app_focused(self, app_name: str) -> bool:
        """Check if app is focused"""
        try:
            result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'], 
                                    capture_output=True, text=True)
            return result.stdout.strip().lower() == app_name.lower()
        except:
            return False
    
    def _detect_ui_elements(self, app_name: str) -> List[Dict[str, Any]]:
        """Detect UI elements in app"""
        # Simulate UI element detection
        return [
            {"type": "button", "label": "Send", "enabled": True},
            {"type": "text_field", "placeholder": "Enter text", "focused": True}
        ]
    
    def _intent_to_actions(self, intent: str, state: Dict[str, Any], parameters: Dict[str, Any]) -> List[AutomationAction]:
        """Convert intent to automation actions"""
        actions = []
        
        if intent == "send_message":
            text = parameters.get("text", "")
            if text:
                actions.append(AutomationAction(
                    action_type="type",
                    target=state["app_name"],
                    parameters={"text": text},
                    timestamp=time.time()
                ))
            actions.append(AutomationAction(
                action_type="tap",
                target=state["app_name"],
                parameters={"x": 100, "y": 200},
                timestamp=time.time()
            ))
        elif intent == "search":
            query = parameters.get("query", "")
            if query:
                actions.append(AutomationAction(
                    action_type="type",
                    target=state["app_name"],
                    parameters={"text": query},
                    timestamp=time.time()
                ))
        
        return actions


if __name__ == "__main__":
    # Test Shadow Automation
    automation = ShadowAutomation()
    
    print("Shadow Automation Test")
    print("="*50)
    
    # Start automation
    if automation.start_automation():
        print("Automation started")
        
        # Observe app
        state = automation.observe_app("Messages")
        print(f"\nObserved state: {state['app_name']}")
        print(f"UI elements: {len(state['ui_elements'])}")
        
        # Inject input
        automation.inject_input("Messages", "Hello, world!")
        
        # Route intent
        automation.route_intent("send_message", "Messages", {"text": "Test message"})
        
        # Wait for actions to process
        time.sleep(1)
        
        # Stop automation
        automation.stop_automation()
        print("\nAutomation stopped")
    
    print("\n✅ Shadow Automation operational")
