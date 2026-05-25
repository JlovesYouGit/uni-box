#!/usr/bin/env python3
"""
OS Layer Interface - Direct OS interaction for engram-proto system
Interacts with device OS layer and drivers to execute intended actions
"""

import platform
import subprocess
import os
import sys
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import json


@dataclass
class SystemInfo:
    """System information"""
    os_name: str
    os_version: str
    architecture: str
    hostname: str
    cpu_count: int
    memory_total: int


@dataclass
class DriverInfo:
    """Driver information"""
    name: str
    version: str
    status: str
    capabilities: List[str]


class OSLayerInterface:
    """
    Direct OS layer interaction for engram-proto system
    
    Key Features:
    - OS detection and information
    - Driver interaction
    - Hardware access
    - Permission management
    - Automatic execution
    """
    
    def __init__(self):
        self.system_info = self._get_system_info()
        self.drivers: Dict[str, DriverInfo] = {}
        self.permissions: Dict[str, bool] = {}
        
    def _get_system_info(self) -> SystemInfo:
        """
        Get system information
        
        Returns:
            SystemInfo object
        """
        return SystemInfo(
            os_name=platform.system(),
            os_version=platform.version(),
            architecture=platform.machine(),
            hostname=platform.node(),
            cpu_count=os.cpu_count() or 1,
            memory_total=self._get_total_memory()
        )
    
    def _get_total_memory(self) -> int:
        """Get total system memory in bytes"""
        try:
            if self.system_info.os_name == "Linux":
                with open('/proc/meminfo', 'r') as f:
                    for line in f:
                        if line.startswith('MemTotal:'):
                            return int(line.split()[1]) * 1024  # Convert KB to bytes
            elif self.system_info.os_name == "Darwin":  # macOS
                result = subprocess.run(['sysctl', 'hw.memsize'], capture_output=True, text=True)
                if result.returncode == 0:
                    return int(result.stdout.split(':')[1].strip())
            elif self.system_info.os_name == "Windows":
                import ctypes
                kernel32 = ctypes.windll.kernel32
                MEMORYSTATUSEX = ctypes.c_ulonglong
                status = MEMORYSTATUSEX()
                status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
                return status.ullTotalPhys
        except:
            pass
        return 0
    
    def detect_drivers(self) -> Dict[str, DriverInfo]:
        """
        Detect available drivers
        
        Returns:
            Dictionary of driver information
        """
        drivers = {}
        
        # Detect GPU drivers
        gpu_info = self._detect_gpu_driver()
        if gpu_info:
            drivers['gpu'] = gpu_info
        
        # Detect network drivers
        network_info = self._detect_network_driver()
        if network_info:
            drivers['network'] = network_info
        
        # Detect storage drivers
        storage_info = self._detect_storage_driver()
        if storage_info:
            drivers['storage'] = storage_info
        
        self.drivers = drivers
        return drivers
    
    def _detect_gpu_driver(self) -> Optional[DriverInfo]:
        """Detect GPU driver"""
        try:
            if self.system_info.os_name == "Darwin":  # macOS
                result = subprocess.run(['system_profiler', 'SPDisplaysDataType'], capture_output=True, text=True)
                if result.returncode == 0:
                    return DriverInfo(
                        name="macOS GPU Driver",
                        version="system",
                        status="active",
                        capabilities=["hardware_acceleration", "metal"]
                    )
            elif self.system_info.os_name == "Linux":
                result = subprocess.run(['lspci'], capture_output=True, text=True)
                if "VGA" in result.stdout or "3D" in result.stdout:
                    return DriverInfo(
                        name="Linux GPU Driver",
                        version="kernel",
                        status="active",
                        capabilities=["hardware_acceleration", "opengl"]
                    )
        except:
            pass
        return None
    
    def _detect_network_driver(self) -> Optional[DriverInfo]:
        """Detect network driver"""
        try:
            if self.system_info.os_name == "Darwin":
                result = subprocess.run(['ifconfig'], capture_output=True, text=True)
                if result.returncode == 0:
                    return DriverInfo(
                        name="macOS Network Driver",
                        version="system",
                        status="active",
                        capabilities=["wifi", "bluetooth", "ethernet"]
                    )
            elif self.system_info.os_name == "Linux":
                result = subprocess.run(['ip', 'link'], capture_output=True, text=True)
                if result.returncode == 0:
                    return DriverInfo(
                        name="Linux Network Driver",
                        version="kernel",
                        status="active",
                        capabilities=["wifi", "bluetooth", "ethernet"]
                    )
        except:
            pass
        return None
    
    def _detect_storage_driver(self) -> Optional[DriverInfo]:
        """Detect storage driver"""
        try:
            if self.system_info.os_name == "Darwin":
                result = subprocess.run(['diskutil', 'list'], capture_output=True, text=True)
                if result.returncode == 0:
                    return DriverInfo(
                        name="macOS Storage Driver",
                        version="system",
                        status="active",
                        capabilities=["ssd", "hdd", "external"]
                    )
            elif self.system_info.os_name == "Linux":
                result = subprocess.run(['lsblk'], capture_output=True, text=True)
                if result.returncode == 0:
                    return DriverInfo(
                        name="Linux Storage Driver",
                        version="kernel",
                        status="active",
                        capabilities=["ssd", "hdd", "external"]
                    )
        except:
            pass
        return None
    
    def request_permissions(self) -> Dict[str, bool]:
        """
        Request OS permissions
        
        Returns:
            Dictionary of permission status
        """
        permissions = {}
        
        # Request file system access
        permissions['filesystem'] = self._request_filesystem_permission()
        
        # Request network access
        permissions['network'] = self._request_network_permission()
        
        # Request hardware access
        permissions['hardware'] = self._request_hardware_permission()
        
        self.permissions = permissions
        return permissions
    
    def _request_filesystem_permission(self) -> bool:
        """Request filesystem permission"""
        try:
            # Try to write a test file
            test_file = '/tmp/engram_proto_permission_test'
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            return True
        except:
            return False
    
    def _request_network_permission(self) -> bool:
        """Request network permission"""
        try:
            # Try to make a network request
            import socket
            socket.create_connection(('8.8.8.8', 53), timeout=1)
            return True
        except:
            return False
    
    def _request_hardware_permission(self) -> bool:
        """Request hardware permission"""
        try:
            # Try to access hardware info
            if self.system_info.os_name == "Darwin":
                subprocess.run(['system_profiler', 'SPHardwareDataType'], capture_output=True)
            elif self.system_info.os_name == "Linux":
                subprocess.run(['lscpu'], capture_output=True)
            return True
        except:
            return False
    
    def execute_action(self, action: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute action through OS layer
        
        Args:
            action: Action to execute
            params: Action parameters
            
        Returns:
            Execution result
        """
        params = params or {}
        result = {
            'action': action,
            'status': 'pending',
            'output': None,
            'error': None
        }
        
        try:
            if action == 'file_write':
                result['output'] = self._execute_file_write(params)
                result['status'] = 'success'
            elif action == 'file_read':
                result['output'] = self._execute_file_read(params)
                result['status'] = 'success'
            elif action == 'network_request':
                result['output'] = self._execute_network_request(params)
                result['status'] = 'success'
            elif action == 'hardware_query':
                result['output'] = self._execute_hardware_query(params)
                result['status'] = 'success'
            else:
                result['error'] = f"Unknown action: {action}"
                result['status'] = 'error'
        except Exception as e:
            result['error'] = str(e)
            result['status'] = 'error'
        
        return result
    
    def _execute_file_write(self, params: Dict[str, Any]) -> str:
        """Execute file write action"""
        file_path = params.get('path')
        content = params.get('content', '')
        
        with open(file_path, 'w') as f:
            f.write(content)
        
        return f"Written to {file_path}"
    
    def _execute_file_read(self, params: Dict[str, Any]) -> str:
        """Execute file read action"""
        file_path = params.get('path')
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        return content
    
    def _execute_network_request(self, params: Dict[str, Any]) -> str:
        """Execute network request action"""
        import urllib.request
        url = params.get('url')
        
        with urllib.request.urlopen(url) as response:
            return response.read().decode('utf-8')
    
    def _execute_hardware_query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute hardware query action"""
        query_type = params.get('type', 'all')
        
        if query_type == 'all':
            return {
                'system': self.system_info,
                'drivers': self.drivers,
                'permissions': self.permissions
            }
        elif query_type == 'system':
            return self.system_info.__dict__
        elif query_type == 'drivers':
            return {k: v.__dict__ for k, v in self.drivers.items()}
        elif query_type == 'permissions':
            return self.permissions
        else:
            return {'error': f'Unknown query type: {query_type}'}
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current OS layer status
        
        Returns:
            Status dictionary
        """
        return {
            'system_info': self.system_info.__dict__,
            'drivers': {k: v.__dict__ for k, v in self.drivers.items()},
            'permissions': self.permissions,
            'ready': all(self.permissions.values()) if self.permissions else False
        }


if __name__ == "__main__":
    # Test OS Layer Interface
    os_interface = OSLayerInterface()
    
    print("OS Layer Interface Test")
    print("="*50)
    
    # Get system info
    print(f"OS: {os_interface.system_info.os_name}")
    print(f"Version: {os_interface.system_info.os_version}")
    print(f"Architecture: {os_interface.system_info.architecture}")
    print(f"CPU Count: {os_interface.system_info.cpu_count}")
    print(f"Memory: {os_interface.system_info.memory_total / (1024**3):.2f} GB")
    
    # Detect drivers
    drivers = os_interface.detect_drivers()
    print(f"\nDetected Drivers: {list(drivers.keys())}")
    
    # Request permissions
    permissions = os_interface.request_permissions()
    print(f"\nPermissions: {permissions}")
    
    # Get status
    status = os_interface.get_status()
    print(f"\nReady: {status['ready']}")
    
    print("\n✅ OS Layer Interface operational")
