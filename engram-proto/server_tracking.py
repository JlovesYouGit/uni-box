#!/usr/bin/env python3
"""
Server Tracking System - Global device state
Tracks global device state across the network
"""

import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class DeviceState:
    """Represents device state"""
    device_id: str
    user_id: str
    hash_chain: str
    active_sessions: int
    location: Dict[str, float]
    intent_tags: List[str]
    last_seen: float
    status: str


class ServerTracker:
    """
    Server tracking system
    
    Key Features:
    - Global device tracking
    - Session management
    - Location tracking
    - Intent tag management
    """
    
    def __init__(self):
        self.devices: Dict[str, DeviceState] = {}
        self.global_sessions: int = 0
        self.total_data_volume: int = 0
        
    def register_device(self, device_id: str, user_id: str, hash_chain: str, 
                      location: Dict[str, float] = None) -> DeviceState:
        """
        Register device with server
        
        Args:
            device_id: Device identifier
            user_id: User identifier
            hash_chain: Device hash chain
            location: Device location (lat, lon)
            
        Returns:
            Device state
        """
        state = DeviceState(
            device_id=device_id,
            user_id=user_id,
            hash_chain=hash_chain,
            active_sessions=0,
            location=location or {"lat": 0.0, "lon": 0.0},
            intent_tags=[],
            last_seen=time.time(),
            status="active"
        )
        
        self.devices[device_id] = state
        return state
    
    def update_device_state(self, device_id: str, active_sessions: int = None, 
                          intent_tags: List[str] = None, status: str = None) -> bool:
        """
        Update device state
        
        Args:
            device_id: Device identifier
            active_sessions: Active session count
            intent_tags: Intent tags
            status: Device status
            
        Returns:
            True if successful
        """
        if device_id not in self.devices:
            return False
        
        if active_sessions is not None:
            old_sessions = self.devices[device_id].active_sessions
            self.devices[device_id].active_sessions = active_sessions
            self.global_sessions += (active_sessions - old_sessions)
        
        if intent_tags is not None:
            self.devices[device_id].intent_tags = intent_tags
        
        if status is not None:
            self.devices[device_id].status = status
        
        self.devices[device_id].last_seen = time.time()
        return True
    
    def update_device_location(self, device_id: str, lat: float, lon: float) -> bool:
        """
        Update device location
        
        Args:
            device_id: Device identifier
            lat: Latitude
            lon: Longitude
            
        Returns:
            True if successful
        """
        if device_id not in self.devices:
            return False
        
        self.devices[device_id].location = {"lat": lat, "lon": lon}
        self.devices[device_id].last_seen = time.time()
        return True
    
    def get_device_state(self, device_id: str) -> Optional[DeviceState]:
        """
        Get device state
        
        Args:
            device_id: Device identifier
            
        Returns:
            Device state or None
        """
        return self.devices.get(device_id)
    
    def get_user_devices(self, user_id: str) -> List[DeviceState]:
        """
        Get all devices for user
        
        Args:
            user_id: User identifier
            
        Returns:
            List of device states
        """
        return [d for d in self.devices.values() if d.user_id == user_id]
    
    def get_devices_by_intent(self, intent: str) -> List[DeviceState]:
        """
        Get devices with specific intent
        
        Args:
            intent: Intent tag
            
        Returns:
            List of device states
        """
        return [d for d in self.devices.values() if intent in d.intent_tags]
    
    def get_devices_by_location(self, lat: float, lon: float, radius: float = 10.0) -> List[DeviceState]:
        """
        Get devices within radius of location
        
        Args:
            lat: Latitude
            lon: Longitude
            radius: Search radius in km
            
        Returns:
            List of device states
        """
        import math
        
        nearby = []
        
        for device in self.devices.values():
            device_lat = device.location.get("lat", 0.0)
            device_lon = device.location.get("lon", 0.0)
            
            # Calculate distance
            distance = self._haversine_distance(lat, lon, device_lat, device_lon)
            
            if distance <= radius:
                nearby.append(device)
        
        return nearby
    
    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate Haversine distance
        
        Args:
            lat1, lon1: First point
            lat2, lon2: Second point
            
        Returns:
            Distance in km
        """
        R = 6371  # Earth radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) *
             math.sin(delta_lon / 2) ** 2)
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def get_global_stats(self) -> Dict[str, Any]:
        """
        Get global statistics
        
        Returns:
            Statistics dictionary
        """
        active_devices = sum(1 for d in self.devices.values() if d.status == "active")
        total_sessions = sum(d.active_sessions for d in self.devices.values())
        
        return {
            "total_devices": len(self.devices),
            "active_devices": active_devices,
            "total_sessions": total_sessions,
            "total_data_volume": self.total_data_volume
        }
    
    def cleanup_stale_devices(self, max_age: float = 3600) -> int:
        """
        Remove stale devices
        
        Args:
            max_age: Maximum age in seconds
            
        Returns:
            Number of devices removed
        """
        current_time = time.time()
        stale_ids = [
            device_id for device_id, device in self.devices.items()
            if current_time - device.last_seen > max_age
        ]
        
        for device_id in stale_ids:
            del self.devices[device_id]
        
        return len(stale_ids)


if __name__ == "__main__":
    # Test Server Tracker
    tracker = ServerTracker()
    
    print("Server Tracking Test")
    print("="*50)
    
    # Register devices
    tracker.register_device("device1", "user1", "hash1", {"lat": 40.7128, "lon": -74.0060})
    tracker.register_device("device2", "user1", "hash2", {"lat": 40.7589, "lon": -73.9851})
    tracker.register_device("device3", "user2", "hash3", {"lat": 37.7749, "lon": -122.4194})
    
    # Update states
    tracker.update_device_state("device1", active_sessions=5, intent_tags=["chat", "message"])
    tracker.update_device_state("device2", active_sessions=3, intent_tags=["search"])
    tracker.update_device_state("device3", active_sessions=2, intent_tags=["navigate"])
    
    # Get user devices
    user1_devices = tracker.get_user_devices("user1")
    print(f"User1 devices: {len(user1_devices)}")
    
    # Get devices by intent
    chat_devices = tracker.get_devices_by_intent("chat")
    print(f"Chat devices: {len(chat_devices)}")
    
    # Get nearby devices
    nearby = tracker.get_devices_by_location(40.7128, -74.0060, radius=50)
    print(f"Nearby devices: {len(nearby)}")
    
    # Get global stats
    stats = tracker.get_global_stats()
    print(f"\nGlobal stats: {stats}")
    
    print("\n✅ Server Tracking operational")
