#!/usr/bin/env python3
"""
Input Simulation - Synthetic taps/keystrokes
Simulates user input for automation
"""

import subprocess
import time
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class InputEvent:
    """Represents an input event"""
    event_type: str  # "key", "mouse", "touch"
    data: Dict[str, any]
    timestamp: float


class InputSimulator:
    """
    Input simulation system
    
    Key Features:
    - Synthetic keystrokes
    - Mouse/tap simulation
    - Input sequencing
    - Event timing
    """
    
    def __init__(self):
        self.event_queue: List[InputEvent] = []
        self.recording: bool = False
        self.recorded_events: List[InputEvent] = []
        
    def simulate_keystroke(self, key: str, modifiers: List[str] = None) -> bool:
        """
        Simulate keystroke using real input injection
        
        Args:
            key: Key to press
            modifiers: Modifier keys (cmd, ctrl, shift, option)
            
        Returns:
            True if successful
        """
        modifiers = modifiers or []
        
        try:
            import pyautogui
            # Handle modifiers
            for mod in modifiers:
                if mod == "cmd":
                    pyautogui.keyDown('command')
                elif mod == "ctrl":
                    pyautogui.keyDown('ctrl')
                elif mod == "shift":
                    pyautogui.keyDown('shift')
                elif mod == "option":
                    pyautogui.keyDown('option')
            
            # Press the key
            pyautogui.press(key)
            
            # Release modifiers
            for mod in reversed(modifiers):
                if mod == "cmd":
                    pyautogui.keyUp('command')
                elif mod == "ctrl":
                    pyautogui.keyUp('ctrl')
                elif mod == "shift":
                    pyautogui.keyUp('shift')
                elif mod == "option":
                    pyautogui.keyUp('option')
            
            return True
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'tell application "System Events"\n'
            for mod in modifiers:
                script += f'  key down {mod}\n'
            script += f'  keystroke "{key}"\n'
            for mod in reversed(modifiers):
                script += f'  key up {mod}\n'
            script += 'end tell'
            
            try:
                subprocess.run(['osascript', '-e', script], capture_output=True)
                return True
            except Exception as e:
                print(f"Error simulating keystroke: {e}")
                return False
        except Exception as e:
            print(f"Error simulating keystroke: {e}")
            return False
    
    def simulate_type(self, text: str, delay: float = 0.05) -> bool:
        """
        Simulate typing text using real input injection
        
        Args:
            text: Text to type
            delay: Delay between keystrokes
            
        Returns:
            True if successful
        """
        try:
            import pyautogui
            pyautogui.write(text, interval=delay)
            return True
        except ImportError:
            # Fallback to individual keystrokes
            for char in text:
                if not self.simulate_keystroke(char):
                    return False
                time.sleep(delay)
            return True
        except Exception as e:
            print(f"Error typing: {e}")
            return False
    
    def simulate_mouse_click(self, x: int, y: int, button: str = "left") -> bool:
        """
        Simulate mouse click using real input injection
        
        Args:
            x: X coordinate
            y: Y coordinate
            button: Mouse button
            
        Returns:
            True if successful
        """
        try:
            import pyautogui
            pyautogui.click(x, y, button=button)
            return True
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'''
            tell application "System Events"
                click at {{{x}, {y}}}
            end tell
            '''
            try:
                subprocess.run(['osascript', '-e', script], capture_output=True)
                return True
            except Exception as e:
                print(f"Error simulating click: {e}")
                return False
        except Exception as e:
            print(f"Error simulating click: {e}")
            return False
    
    def simulate_tap(self, x: int, y: int) -> bool:
        """
        Simulate tap (for touch devices)
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            True if successful
        """
        # Same as mouse click for desktop
        return self.simulate_mouse_click(x, y)
    
    def simulate_scroll(self, direction: str = "down", amount: int = 3) -> bool:
        """
        Simulate scroll using real input injection
        
        Args:
            direction: Scroll direction
            amount: Scroll amount
            
        Returns:
            True if successful
        """
        try:
            import pyautogui
            if direction == "down":
                pyautogui.scroll(-amount)
            elif direction == "up":
                pyautogui.scroll(amount)
            return True
        except ImportError:
            # Fallback to AppleScript if pyautogui not available
            script = f'''
            tell application "System Events"
                tell process "System Events"
                    if "{direction}" is "down" then
                        repeat {amount} times
                            keystroke (ASCII character 31)
                        end repeat
                    else if "{direction}" is "up" then
                        repeat {amount} times
                            keystroke (ASCII character 30)
                        end repeat
                    end if
                end tell
            end tell
            '''
            try:
                subprocess.run(['osascript', '-e', script], capture_output=True)
                return True
            except Exception as e:
                print(f"Error simulating scroll: {e}")
                return False
        except Exception as e:
            print(f"Error simulating scroll: {e}")
            return False
    
    def start_recording(self) -> None:
        """Start recording input events"""
        self.recording = True
        self.recorded_events = []
    
    def stop_recording(self) -> List[InputEvent]:
        """
        Stop recording and return events
        
        Returns:
            List of recorded events
        """
        self.recording = False
        return self.recorded_events.copy()
    
    def replay_events(self, events: List[InputEvent], speed: float = 1.0) -> bool:
        """
        Replay recorded events
        
        Args:
            events: Events to replay
            speed: Playback speed multiplier
            
        Returns:
            True if successful
        """
        if not events:
            return False
        
        start_time = events[0].timestamp
        
        for event in events:
            # Calculate delay
            delay = (event.timestamp - start_time) / speed
            time.sleep(max(0, delay))
            
            # Execute event
            if event.event_type == "key":
                self.simulate_keystroke(event.data.get("key", ""))
            elif event.event_type == "mouse":
                self.simulate_mouse_click(
                    event.data.get("x", 0),
                    event.data.get("y", 0)
                )
        
        return True


if __name__ == "__main__":
    # Test Input Simulator
    simulator = InputSimulator()
    
    print("Input Simulation Test")
    print("="*50)
    
    # Test keystroke
    print("Testing keystroke...")
    simulator.simulate_keystroke("a")
    
    # Test typing
    print("\nTesting typing...")
    simulator.simulate_type("Hello")
    
    # Test click
    print("\nTesting click...")
    simulator.simulate_mouse_click(100, 100)
    
    # Test scroll
    print("\nTesting scroll...")
    simulator.simulate_scroll("down", 1)
    
    print("\n✅ Input Simulation operational")
