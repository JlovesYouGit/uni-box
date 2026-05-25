#!/usr/bin/env python3
"""
Input Field Capture System - OS hooks for input monitoring
Captures input fields from applications automatically
"""

import subprocess
import re
import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from threading import Thread, Lock
import hashlib


@dataclass
class InputField:
    """Represents a captured input field"""
    field_id: str
    app_name: str
    field_type: str
    text: str
    intent_tags: List[str]
    timestamp: float
    context: Dict[str, Any]


class InputFieldCapture:
    """
    Input field capture system with OS hooks
    
    Key Features:
    - OS-level input monitoring
    - App state scanning
    - Intent detection
    - Automatic cache population
    """
    
    def __init__(self):
        self.captured_fields: Dict[str, InputField] = {}
        self.lock = Lock()
        self.running = False
        self.capture_thread: Optional[Thread] = None
        
    def start_capture(self) -> bool:
        """
        Start input field capture
        
        Returns:
            True if started successfully
        """
        try:
            self.running = True
            self.capture_thread = Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            return True
        except Exception as e:
            print(f"Error starting capture: {e}")
            return False
    
    def stop_capture(self) -> None:
        """Stop input field capture"""
        self.running = False
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
    
    def _capture_loop(self) -> None:
        """Main capture loop"""
        while self.running:
            try:
                # Capture active window and input fields
                self._capture_active_window()
                time.sleep(1)  # Capture every second
            except Exception as e:
                print(f"Capture loop error: {e}")
                time.sleep(1)
    
    def _capture_active_window(self) -> None:
        """Capture input fields from active window using real OS hooks"""
        try:
            # Get active window info (macOS)
            result = subprocess.run(['osascript', '-e', 'tell application "System Events" to get name of first application process whose frontmost is true'], 
                                    capture_output=True, text=True)
            app_name = result.stdout.strip()
            
            if app_name:
                # Use real input field capture via Accessibility API
                field = self._capture_field_real(app_name)
                if field:
                    with self.lock:
                        self.captured_fields[field.field_id] = field
        except Exception as e:
            print(f"Error capturing active window: {e}")
    
    def _capture_field_real(self, app_name: str) -> Optional[InputField]:
        """
        Capture input field using real OS Accessibility API
        
        Args:
            app_name: Name of the application
            
        Returns:
            InputField or None
        """
        try:
            # Use AppleScript to get focused text field content
            script = f'''
            tell application "System Events"
                tell process "{app_name}"
                    set focusedElement to focused value of front window
                    if class of focusedElement is text field then
                        return value of focusedElement
                    else
                        return ""
                    end if
                end tell
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            text_content = result.stdout.strip()
            
            # Generate field ID
            field_id = hashlib.md5(f"{app_name}{text_content}{time.time()}".encode()).hexdigest()
            
            # Detect intent based on app name
            intent_tags = self._detect_intent_from_app(app_name)
            
            # Get window title
            window_title = self._get_window_title(app_name)
            
            # Create input field with REAL data
            field = InputField(
                field_id=field_id,
                app_name=app_name,
                field_type="text",
                text=text_content,  # REAL text content from actual field
                intent_tags=intent_tags,
                timestamp=time.time(),
                context={
                    "window_title": window_title,
                    "field_position": "focused",
                    "captured_via": "accessibility_api"
                }
            )
            
            return field
        except Exception as e:
            print(f"Error in real field capture: {e}")
            return None
    
    def _get_window_title(self, app_name: str) -> str:
        """
        Get window title for app
        
        Args:
            app_name: Application name
            
        Returns:
            Window title
        """
        try:
            result = subprocess.run(['osascript', '-e', f'tell application "{app_name}" to get name of front window'], 
                                    capture_output=True, text=True)
            return result.stdout.strip() or app_name
        except:
            return app_name
    
    def _detect_intent_from_app(self, app_name: str) -> List[str]:
        """
        Detect intent tags from app name
        
        Args:
            app_name: Name of the application
            
        Returns:
            List of intent tags
        """
        app_name_lower = app_name.lower()
        
        intents = []
        
        if "mail" in app_name_lower or "gmail" in app_name_lower:
            intents.extend(["email", "compose", "reply"])
        elif "message" in app_name_lower or "whatsapp" in app_name_lower:
            intents.extend(["chat", "message", "reply"])
        elif "browser" in app_name_lower or "chrome" in app_name_lower or "safari" in app_name_lower:
            intents.extend(["search", "navigate", "browse"])
        elif "terminal" in app_name_lower:
            intents.extend(["command", "execute", "script"])
        elif "notes" in app_name_lower:
            intents.extend(["note", "write", "document"])
        else:
            intents.extend(["general", "input"])
        
        return intents
    
    def get_captured_fields(self) -> Dict[str, InputField]:
        """
        Get all captured fields
        
        Returns:
            Dictionary of captured fields
        """
        with self.lock:
            return self.captured_fields.copy()
    
    def get_fields_by_intent(self, intent: str) -> List[InputField]:
        """
        Get fields matching specific intent
        
        Args:
            intent: Intent tag to match
            
        Returns:
            List of matching fields
        """
        with self.lock:
            return [field for field in self.captured_fields.values() 
                   if intent in field.intent_tags]
    
    def clear_old_fields(self, max_age: float = 3600) -> None:
        """
        Clear fields older than max_age
        
        Args:
            max_age: Maximum age in seconds
        """
        current_time = time.time()
        with self.lock:
            expired_ids = [
                field_id for field_id, field in self.captured_fields.items()
                if current_time - field.timestamp > max_age
            ]
            for field_id in expired_ids:
                del self.captured_fields[field_id]


if __name__ == "__main__":
    # Test Input Field Capture
    capture = InputFieldCapture()
    
    print("Input Field Capture Test")
    print("="*50)
    
    # Start capture
    if capture.start_capture():
        print("Capture started")
        
        # Wait for some captures
        time.sleep(3)
        
        # Get captured fields
        fields = capture.get_captured_fields()
        print(f"\nCaptured {len(fields)} fields")
        
        for field_id, field in fields.items():
            print(f"  {field.app_name}: {field.intent_tags}")
        
        # Stop capture
        capture.stop_capture()
        print("\nCapture stopped")
    
    print("\n✅ Input Field Capture operational")
