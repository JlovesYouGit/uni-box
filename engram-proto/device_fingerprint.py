#!/usr/bin/env python3
"""
Device Fingerprint Hash - Comprehensive hardware+OS+user hash
Generates comprehensive device fingerprint
"""

import hashlib
import platform
import subprocess
from typing import Dict, Any, Optional


class DeviceFingerprint:
    """
    Device fingerprint generation system
    
    Key Features:
    - Hardware fingerprinting
    - OS fingerprinting
    - User fingerprinting
    - Codebase fingerprinting
    - Comprehensive hash generation
    """
    
    def __init__(self):
        self.hardware_info = self._get_hardware_info()
        self.os_info = self._get_os_info()
        
    def _get_hardware_info(self) -> Dict[str, Any]:
        """Get hardware information"""
        info = {
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": platform.cpu_count(),
        }
        
        # Get memory info
        try:
            if platform.system() == "Darwin":  # macOS
                result = subprocess.run(['sysctl', 'hw.memsize'], capture_output=True, text=True)
                if result.returncode == 0:
                    info["memory"] = int(result.stdout.split(':')[1].strip())
            elif platform.system() == "Linux":
                with open('/proc/meminfo', 'r') as f:
                    for line in f:
                        if line.startswith('MemTotal:'):
                            info["memory"] = int(line.split()[1]) * 1024
        except:
            info["memory"] = 0
        
        return info
    
    def _get_os_info(self) -> Dict[str, Any]:
        """Get OS information"""
        return {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "hostname": platform.node()
        }
    
    def generate_fingerprint(self, user_id: str, device_id: str, codebase_hash: str = None) -> str:
        """
        Generate comprehensive device fingerprint
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            codebase_hash: Optional codebase hash
            
        Returns:
            Fingerprint hash
        """
        # Combine all information
        fingerprint_data = {
            "hardware": self.hardware_info,
            "os": self.os_info,
            "user_id": user_id,
            "device_id": device_id,
            "codebase_hash": codebase_hash or ""
        }
        
        # Create hash
        import json
        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(fingerprint_str.encode()).hexdigest()
    
    def generate_hardware_hash(self) -> str:
        """
        Generate hardware-only hash
        
        Returns:
            Hardware hash
        """
        import json
        hardware_str = json.dumps(self.hardware_info, sort_keys=True)
        return hashlib.sha256(hardware_str.encode()).hexdigest()
    
    def generate_os_hash(self) -> str:
        """
        Generate OS-only hash
        
        Returns:
            OS hash
        """
        import json
        os_str = json.dumps(self.os_info, sort_keys=True)
        return hashlib.sha256(os_str.encode()).hexdigest()
    
    def generate_user_hash(self, user_id: str) -> str:
        """
        Generate user hash
        
        Args:
            user_id: User identifier
            
        Returns:
            User hash
        """
        return hashlib.sha256(user_id.encode()).hexdigest()
    
    def verify_fingerprint(self, fingerprint: str, user_id: str, device_id: str, codebase_hash: str = None) -> bool:
        """
        Verify fingerprint matches current device
        
        Args:
            fingerprint: Fingerprint to verify
            user_id: User identifier
            device_id: Device identifier
            codebase_hash: Optional codebase hash
            
        Returns:
            True if fingerprint matches
        """
        current = self.generate_fingerprint(user_id, device_id, codebase_hash)
        return current == fingerprint


if __name__ == "__main__":
    # Test Device Fingerprint
    fingerprint = DeviceFingerprint()
    
    print("Device Fingerprint Test")
    print("="*50)
    
    # Get hardware info
    print(f"Hardware: {fingerprint.hardware_info}")
    
    # Get OS info
    print(f"\nOS: {fingerprint.os_info}")
    
    # Generate comprehensive fingerprint
    fp = fingerprint.generate_fingerprint("user123", "device1")
    print(f"\nFingerprint: {fp[:32]}...")
    
    # Generate individual hashes
    hw_hash = fingerprint.generate_hardware_hash()
    os_hash = fingerprint.generate_os_hash()
    user_hash = fingerprint.generate_user_hash("user123")
    
    print(f"Hardware hash: {hw_hash[:16]}...")
    print(f"OS hash: {os_hash[:16]}...")
    print(f"User hash: {user_hash[:16]}...")
    
    # Verify fingerprint
    is_valid = fingerprint.verify_fingerprint(fp, "user123", "device1")
    print(f"\nVerification: {is_valid}")
    
    print("\n✅ Device Fingerprint operational")
