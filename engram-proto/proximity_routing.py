#!/usr/bin/env python3
"""
Proximity-Based Routing - Find best proximity nodes
Routes requests based on network proximity
"""

import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class NetworkNode:
    """Represents a network node"""
    node_id: str
    ip_address: str
    latitude: float
    longitude: float
    latency: float
    bandwidth: float


class ProximityRouter:
    """
    Proximity-based routing system
    
    Key Features:
    - Geographic proximity
    - Latency-based routing
    - Bandwidth awareness
    - Optimal node selection
    """
    
    def __init__(self):
        self.nodes: Dict[str, NetworkNode] = {}
        self.client_location: Tuple[float, float] = (0.0, 0.0)  # Default
        
    def set_client_location(self, latitude: float, longitude: float) -> None:
        """
        Set client location
        
        Args:
            latitude: Client latitude
            longitude: Client longitude
        """
        self.client_location = (latitude, longitude)
        
    def register_node(self, node_id: str, ip_address: str, latitude: float, 
                      longitude: float, latency: float = 0.0, bandwidth: float = 1000.0) -> None:
        """
        Register network node
        
        Args:
            node_id: Node identifier
            ip_address: IP address
            latitude: Node latitude
            longitude: Node longitude
            latency: Node latency in ms
            bandwidth: Node bandwidth in Mbps
        """
        self.nodes[node_id] = NetworkNode(
            node_id=node_id,
            ip_address=ip_address,
            latitude=latitude,
            longitude=longitude,
            latency=latency,
            bandwidth=bandwidth
        )
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate Haversine distance between two points
        
        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates
            
        Returns:
            Distance in kilometers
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
    
    def find_proximal_nodes(self, max_distance: float = 100.0) -> List[str]:
        """
        Find nodes within max distance
        
        Args:
            max_distance: Maximum distance in km
            
        Returns:
            List of node IDs
        """
        client_lat, client_lon = self.client_location
        proximal = []
        
        for node_id, node in self.nodes.items():
            distance = self.calculate_distance(
                client_lat, client_lon,
                node.latitude, node.longitude
            )
            
            if distance <= max_distance:
                proximal.append((node_id, distance))
        
        # Sort by distance
        proximal.sort(key=lambda x: x[1])
        
        return [node_id for node_id, _ in proximal]
    
    def find_best_node(self) -> Optional[str]:
        """
        Find best node based on proximity, latency, and bandwidth
        
        Returns:
            Best node ID or None
        """
        if not self.nodes:
            return None
        
        client_lat, client_lon = self.client_location
        scored_nodes = []
        
        for node_id, node in self.nodes.items():
            # Calculate distance
            distance = self.calculate_distance(
                client_lat, client_lon,
                node.latitude, node.longitude
            )
            
            # Score: lower distance, lower latency, higher bandwidth is better
            distance_score = 1.0 / (distance + 1)
            latency_score = 1.0 / (node.latency + 1)
            bandwidth_score = node.bandwidth / 1000.0
            
            # Combined score
            total_score = distance_score * 0.4 + latency_score * 0.3 + bandwidth_score * 0.3
            
            scored_nodes.append((total_score, node_id))
        
        # Return highest scoring node
        scored_nodes.sort(key=lambda x: x[0], reverse=True)
        return scored_nodes[0][1]
    
    def update_node_latency(self, node_id: str, latency: float) -> None:
        """
        Update node latency
        
        Args:
            node_id: Node identifier
            latency: New latency in ms
        """
        if node_id in self.nodes:
            self.nodes[node_id].latency = latency
    
    def update_node_bandwidth(self, node_id: str, bandwidth: float) -> None:
        """
        Update node bandwidth
        
        Args:
            node_id: Node identifier
            bandwidth: New bandwidth in Mbps
        """
        if node_id in self.nodes:
            self.nodes[node_id].bandwidth = bandwidth


if __name__ == "__main__":
    # Test Proximity Router
    router = ProximityRouter()
    
    print("Proximity Routing Test")
    print("="*50)
    
    # Set client location (New York)
    router.set_client_location(40.7128, -74.0060)
    
    # Register nodes
    router.register_node("node1", "192.168.1.1", 40.7128, -74.0060, latency=5, bandwidth=1000)  # Same location
    router.register_node("node2", "192.168.1.2", 40.7589, -73.9851, latency=15, bandwidth=500)  # Nearby
    router.register_node("node3", "192.168.1.3", 37.7749, -122.4194, latency=100, bandwidth=200)  # San Francisco
    
    # Find proximal nodes
    proximal = router.find_proximal_nodes(max_distance=50)
    print(f"Proximal nodes (50km): {proximal}")
    
    # Find best node
    best = router.find_best_node()
    print(f"Best node: {best}")
    
    print("\n✅ Proximity Routing operational")
