#!/usr/bin/env python3
"""
Smart Routing Decisions - Intent-based routing
Routes requests based on intent and device capabilities
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import random


@dataclass
class RoutingDecision:
    """Represents a routing decision"""
    target: str  # "local", "mesh", "server"
    device_id: Optional[str]
    confidence: float
    reason: str


@dataclass
class DeviceCapability:
    """Represents device capabilities"""
    device_id: str
    capabilities: List[str]
    load: float
    latency: float


class SmartRouter:
    """
    Smart routing system
    
    Key Features:
    - Intent-based routing
    - Load balancing
    - Latency awareness
    - Capability matching
    """
    
    def __init__(self):
        self.devices: Dict[str, DeviceCapability] = {}
        self.routing_history: List[RoutingDecision] = []
        
    def register_device(self, device_id: str, capabilities: List[str], load: float = 0.0, latency: float = 0.0) -> None:
        """
        Register device
        
        Args:
            device_id: Device identifier
            capabilities: List of device capabilities
            load: Current device load (0.0 to 1.0)
            latency: Device latency in ms
        """
        self.devices[device_id] = DeviceCapability(
            device_id=device_id,
            capabilities=capabilities,
            load=load,
            latency=latency
        )
    
    def route_request(self, intent: str, context: Dict[str, Any] = None) -> RoutingDecision:
        """
        Route request based on intent
        
        Args:
            intent: User intent
            context: Additional context
            
        Returns:
            Routing decision
        """
        context = context or {}
        
        # Check if offline
        if context.get("offline", False):
            return RoutingDecision(
                target="local",
                device_id=None,
                confidence=0.9,
                reason="Offline mode - routing locally"
            )
        
        # Check if private data
        if context.get("private", False):
            return RoutingDecision(
                target="local",
                device_id=None,
                confidence=0.95,
                reason="Private data - routing locally"
            )
        
        # Find best device for intent
        best_device = self._find_best_device(intent)
        
        if best_device:
            return RoutingDecision(
                target="mesh",
                device_id=best_device.device_id,
                confidence=0.8,
                reason=f"Routing to device with matching capability: {best_device.capabilities}"
            )
        else:
            return RoutingDecision(
                target="server",
                device_id=None,
                confidence=0.7,
                reason="No matching device - routing to server"
            )
    
    def _find_best_device(self, intent: str) -> Optional[DeviceCapability]:
        """
        Find best device for intent
        
        Args:
            intent: User intent
            
        Returns:
            Best device or None
        """
        # Filter devices with matching capability
        matching_devices = [
            device for device in self.devices.values()
            if intent in device.capabilities or "general" in device.capabilities
        ]
        
        if not matching_devices:
            return None
        
        # Score devices based on load and latency
        scored_devices = []
        for device in matching_devices:
            score = (1.0 - device.load) * 0.6 + (1.0 / (device.latency + 1)) * 0.4
            scored_devices.append((score, device))
        
        # Return highest scoring device
        scored_devices.sort(key=lambda x: x[0], reverse=True)
        return scored_devices[0][1]
    
    def update_device_load(self, device_id: str, load: float) -> None:
        """
        Update device load
        
        Args:
            device_id: Device identifier
            load: New load value (0.0 to 1.0)
        """
        if device_id in self.devices:
            self.devices[device_id].load = load
    
    def update_device_latency(self, device_id: str, latency: float) -> None:
        """
        Update device latency
        
        Args:
            device_id: Device identifier
            latency: New latency in ms
        """
        if device_id in self.devices:
            self.devices[device_id].latency = latency
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """
        Get routing statistics
        
        Returns:
            Statistics dictionary
        """
        if not self.routing_history:
            return {"total_routes": 0}
        
        target_counts = {}
        for decision in self.routing_history:
            target_counts[decision.target] = target_counts.get(decision.target, 0) + 1
        
        return {
            "total_routes": len(self.routing_history),
            "target_distribution": target_counts,
            "registered_devices": len(self.devices)
        }


if __name__ == "__main__":
    # Test Smart Router
    router = SmartRouter()
    
    print("Smart Routing Test")
    print("="*50)
    
    # Register devices
    router.register_device("device1", ["search", "navigate"], load=0.3, latency=10)
    router.register_device("device2", ["send_message", "read"], load=0.5, latency=20)
    router.register_device("device3", ["general"], load=0.2, latency=15)
    
    # Test routing
    decision1 = router.route_request("search")
    print(f"Search route: {decision1.target} -> {decision1.device_id}")
    
    decision2 = router.route_request("send_message")
    print(f"Send message route: {decision2.target} -> {decision2.device_id}")
    
    decision3 = router.route_request("unknown", {"offline": True})
    print(f"Offline route: {decision3.target} ({decision3.reason})")
    
    # Get stats
    stats = router.get_routing_stats()
    print(f"\nRouting stats: {stats}")
    
    print("\n✅ Smart Routing operational")
