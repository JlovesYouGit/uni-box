#!/usr/bin/env python3
"""
Hardware Monitoring - Real-time CPU/GPU/battery stats
Monitors hardware performance in real-time
"""

import subprocess
import time
import psutil
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class HardwareStats:
    """Represents hardware statistics"""
    cpu_usage: float
    cpu_count: int
    memory_usage: float
    memory_total: int
    memory_available: int
    disk_usage: float
    disk_total: int
    disk_free: int
    battery_percent: Optional[float]
    battery_plugged: bool
    network_sent: int
    network_recv: int
    timestamp: float


class HardwareMonitor:
    """
    Hardware monitoring system
    
    Key Features:
    - CPU monitoring
    - Memory monitoring
    - Disk monitoring
    - Battery monitoring
    - Network monitoring
    """
    
    def __init__(self):
        self.history: List[HardwareStats] = []
        self.max_history = 100
        
    def get_stats(self) -> HardwareStats:
        """
        Get current hardware statistics
        
        Returns:
            HardwareStats object
        """
        # CPU stats
        cpu_usage = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count()
        
        # Memory stats
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        memory_total = memory.total
        memory_available = memory.available
        
        # Disk stats
        disk = psutil.disk_usage('/')
        disk_usage = disk.percent
        disk_total = disk.total
        disk_free = disk.free
        
        # Battery stats
        battery_percent = None
        battery_plugged = False
        try:
            battery = psutil.sensors_battery()
            if battery:
                battery_percent = battery.percent
                battery_plugged = battery.power_plugged
        except:
            pass
        
        # Network stats
        network = psutil.net_io_counters()
        network_sent = network.bytes_sent
        network_recv = network.bytes_recv
        
        stats = HardwareStats(
            cpu_usage=cpu_usage,
            cpu_count=cpu_count,
            memory_usage=memory_usage,
            memory_total=memory_total,
            memory_available=memory_available,
            disk_usage=disk_usage,
            disk_total=disk_total,
            disk_free=disk_free,
            battery_percent=battery_percent,
            battery_plugged=battery_plugged,
            network_sent=network_sent,
            network_recv=network_recv,
            timestamp=time.time()
        )
        
        # Add to history
        self.history.append(stats)
        if len(self.history) > self.max_history:
            self.history.pop(0)
        
        return stats
    
    def get_cpu_stats(self) -> Dict[str, Any]:
        """
        Get CPU-specific statistics
        
        Returns:
            CPU statistics dictionary
        """
        return {
            "usage_percent": psutil.cpu_percent(interval=0.1),
            "count": psutil.cpu_count(),
            "count_logical": psutil.cpu_count(logical=True),
            "freq": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
        }
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """
        Get memory-specific statistics
        
        Returns:
            Memory statistics dictionary
        """
        memory = psutil.virtual_memory()
        return {
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "free": memory.free,
            "percent": memory.percent
        }
    
    def get_gpu_stats(self) -> Dict[str, Any]:
        """
        Get GPU statistics (if available)
        
        Returns:
            GPU statistics dictionary
        """
        try:
            import GPUtil
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                return {
                    "name": gpu.name,
                    "load": gpu.load * 100,
                    "memory_used": gpu.memoryUsed,
                    "memory_total": gpu.memoryTotal,
                    "temperature": gpu.temperature
                }
        except:
            pass
        
        return {"status": "not_available"}
    
    def get_battery_stats(self) -> Dict[str, Any]:
        """
        Get battery statistics
        
        Returns:
            Battery statistics dictionary
        """
        try:
            battery = psutil.sensors_battery()
            if battery:
                return {
                    "percent": battery.percent,
                    "power_plugged": battery.power_plugged,
                    "secsleft": battery.secsleft
                }
        except:
            pass
        
        return {"status": "not_available"}
    
    def get_network_stats(self) -> Dict[str, Any]:
        """
        Get network statistics
        
        Returns:
            Network statistics dictionary
        """
        network = psutil.net_io_counters()
        return {
            "bytes_sent": network.bytes_sent,
            "bytes_recv": network.bytes_recv,
            "packets_sent": network.packets_sent,
            "packets_recv": network.packets_recv
        }
    
    def get_average_stats(self, duration: float = 60.0) -> Optional[HardwareStats]:
        """
        Get average statistics over duration
        
        Args:
            duration: Duration in seconds
            
        Returns:
            Average stats or None
        """
        current_time = time.time()
        recent_stats = [
            s for s in self.history
            if current_time - s.timestamp <= duration
        ]
        
        if not recent_stats:
            return None
        
        # Calculate averages
        avg_cpu = sum(s.cpu_usage for s in recent_stats) / len(recent_stats)
        avg_memory = sum(s.memory_usage for s in recent_stats) / len(recent_stats)
        
        # Return stats with averaged values
        latest = recent_stats[-1]
        return HardwareStats(
            cpu_usage=avg_cpu,
            cpu_count=latest.cpu_count,
            memory_usage=avg_memory,
            memory_total=latest.memory_total,
            memory_available=latest.memory_available,
            disk_usage=latest.disk_usage,
            disk_total=latest.disk_total,
            disk_free=latest.disk_free,
            battery_percent=latest.battery_percent,
            battery_plugged=latest.battery_plugged,
            network_sent=latest.network_sent,
            network_recv=latest.network_recv,
            timestamp=current_time
        )
    
    def clear_history(self) -> None:
        """Clear history"""
        self.history.clear()


if __name__ == "__main__":
    # Test Hardware Monitor
    monitor = HardwareMonitor()
    
    print("Hardware Monitor Test")
    print("="*50)
    
    # Get current stats
    stats = monitor.get_stats()
    print(f"CPU: {stats.cpu_usage}% ({stats.cpu_count} cores)")
    print(f"Memory: {stats.memory_usage}% ({stats.memory_total / (1024**3):.2f} GB)")
    print(f"Disk: {stats.disk_usage}% ({stats.disk_total / (1024**3):.2f} GB)")
    print(f"Battery: {stats.battery_percent}% (plugged: {stats.battery_plugged})")
    
    # Get detailed stats
    cpu_stats = monitor.get_cpu_stats()
    print(f"\nCPU details: {cpu_stats}")
    
    memory_stats = monitor.get_memory_stats()
    print(f"Memory details: {memory_stats}")
    
    battery_stats = monitor.get_battery_stats()
    print(f"Battery details: {battery_stats}")
    
    network_stats = monitor.get_network_stats()
    print(f"Network details: {network_stats}")
    
    print("\n✅ Hardware Monitor operational")
