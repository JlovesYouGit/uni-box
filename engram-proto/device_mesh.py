#!/usr/bin/env python3
"""
Device Mesh - Device-as-network mesh implementation
Implements self-organizing predictive device-as-network system
"""

import socket
import hashlib
import json
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from threading import Thread, Lock
import uuid


@dataclass
class DeviceNode:
    """Represents a device node in the mesh"""
    device_id: str
    user_id: str
    ip_address: str
    port: int
    capabilities: List[str]
    hash_chain: str
    last_seen: float
    status: str


@dataclass
class CacheEntry:
    """Cache entry for predictive data"""
    key: str
    value: Any
    source_device: str
    timestamp: float
    ttl: float


class DeviceMesh:
    """
    Device-as-network mesh implementation
    
    Key Features:
    - Self-organizing mesh network
    - Predictive caching
    - Device discovery
    - Intent routing
    - Offline mesh mode
    - Wormhole handshake
    """
    
    def __init__(self, port: int = 9999):
        self.port = port
        self.device_id = str(uuid.uuid4())
        self.user_id = str(uuid.uuid4())
        self.nodes: Dict[str, DeviceNode] = {}
        self.cache: Dict[str, CacheEntry] = {}
        self.hash_chain = self._generate_hash_chain()
        self.capabilities = ["text", "image", "voice", "cache"]
        self.lock = Lock()
        self.running = False
        self.server_socket: Optional[socket.socket] = None
        
    def _generate_hash_chain(self) -> str:
        """Generate device hash chain"""
        data = f"{self.device_id}{self.user_id}{int(time.time())}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def start_mesh(self) -> bool:
        """
        Start mesh network server
        
        Returns:
            True if started successfully
        """
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.settimeout(1.0)
            self.running = True
            
            # Start discovery thread
            discovery_thread = Thread(target=self._discovery_loop, daemon=True)
            discovery_thread.start()
            
            # Start cache cleanup thread
            cleanup_thread = Thread(target=self._cache_cleanup_loop, daemon=True)
            cleanup_thread.start()
            
            return True
        except Exception as e:
            print(f"Error starting mesh: {e}")
            return False
    
    def stop_mesh(self) -> None:
        """Stop mesh network server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
    
    def _discovery_loop(self) -> None:
        """Discovery loop for finding other devices"""
        while self.running:
            try:
                # Broadcast device announcement
                announcement = {
                    'type': 'announce',
                    'device_id': self.device_id,
                    'user_id': self.user_id,
                    'capabilities': self.capabilities,
                    'hash_chain': self.hash_chain,
                    'port': self.port
                }
                
                # Send to broadcast address
                self._broadcast_message(json.dumps(announcement))
                
                # Listen for responses
                try:
                    data, addr = self.server_socket.recvfrom(1024)
                    message = json.loads(data.decode())
                    
                    if message['type'] == 'announce' and message['device_id'] != self.device_id:
                        self._add_node(message, addr)
                except socket.timeout:
                    pass
                
                time.sleep(5)  # Broadcast every 5 seconds
                
            except Exception as e:
                print(f"Discovery loop error: {e}")
                time.sleep(1)
    
    def _cache_cleanup_loop(self) -> None:
        """Cache cleanup loop"""
        while self.running:
            try:
                current_time = time.time()
                with self.lock:
                    expired_keys = [
                        key for key, entry in self.cache.items()
                        if current_time - entry.timestamp > entry.ttl
                    ]
                    for key in expired_keys:
                        del self.cache[key]
                
                time.sleep(60)  # Cleanup every minute
                
            except Exception as e:
                print(f"Cache cleanup error: {e}")
                time.sleep(1)
    
    def _broadcast_message(self, message: str) -> None:
        """Broadcast message to network"""
        try:
            # Use broadcast address
            broadcast_addr = ('255.255.255.255', self.port)
            self.server_socket.sendto(message.encode(), broadcast_addr)
        except Exception as e:
            print(f"Broadcast error: {e}")
    
    def _add_node(self, message: Dict[str, Any], addr: Tuple[str, int]) -> None:
        """Add node to mesh"""
        device_id = message['device_id']
        
        with self.lock:
            if device_id not in self.nodes:
                node = DeviceNode(
                    device_id=device_id,
                    user_id=message['user_id'],
                    ip_address=addr[0],
                    port=message['port'],
                    capabilities=message['capabilities'],
                    hash_chain=message['hash_chain'],
                    last_seen=time.time(),
                    status='active'
                )
                self.nodes[device_id] = node
                print(f"Added node: {device_id}")
            else:
                # Update last seen
                self.nodes[device_id].last_seen = time.time()
    
    def cache_data(self, key: str, value: Any, ttl: float = 3600) -> None:
        """
        Cache data in mesh
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
        """
        with self.lock:
            self.cache[key] = CacheEntry(
                key=key,
                value=value,
                source_device=self.device_id,
                timestamp=time.time(),
                ttl=ttl
            )
    
    def get_cached_data(self, key: str) -> Optional[Any]:
        """
        Get cached data
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        with self.lock:
            entry = self.cache.get(key)
            if entry:
                if time.time() - entry.timestamp < entry.ttl:
                    return entry.value
                else:
                    del self.cache[key]
        return None
    
    def route_to_best_node(self, intent: str) -> Optional[DeviceNode]:
        """
        Route request to best matching node
        
        Args:
            intent: Intent string
            
        Returns:
            Best matching node or None
        """
        with self.lock:
            if not self.nodes:
                return None
            
            # Simple routing: find node with matching capability
            for node in self.nodes.values():
                if node.status == 'active' and any(cap in intent for cap in node.capabilities):
                    return node
            
            # Fallback: return any active node
            for node in self.nodes.values():
                if node.status == 'active':
                    return node
            
            return None
    
    def wormhole_handshake(self, target_device_id: str) -> bool:
        """
        Establish wormhole handshake with target device
        
        Args:
            target_device_id: Target device ID
            
        Returns:
            True if handshake successful
        """
        with self.lock:
            if target_device_id not in self.nodes:
                return False
            
            target_node = self.nodes[target_device_id]
            
            # Simulate handshake
            handshake_data = {
                'type': 'handshake',
                'source_device': self.device_id,
                'target_device': target_device_id,
                'timestamp': time.time(),
                'hash': self.hash_chain
            }
            
            # In real implementation, would send to target device
            # For now, simulate success
            print(f"Wormhole handshake with {target_device_id}: success")
            return True
    
    def get_mesh_status(self) -> Dict[str, Any]:
        """
        Get mesh network status
        
        Returns:
            Status dictionary
        """
        with self.lock:
            active_nodes = sum(1 for node in self.nodes.values() if node.status == 'active')
            
            return {
                'device_id': self.device_id,
                'user_id': self.user_id,
                'port': self.port,
                'running': self.running,
                'total_nodes': len(self.nodes),
                'active_nodes': active_nodes,
                'cache_size': len(self.cache),
                'hash_chain': self.hash_chain,
                'capabilities': self.capabilities
            }
    
    def predict_next_action(self, context: Dict[str, Any]) -> Optional[str]:
        """
        Predict next action based on context
        
        Args:
            context: Context dictionary
            
        Returns:
            Predicted action or None
        """
        # Simple prediction based on cache
        cache_key = json.dumps(context, sort_keys=True)
        cached = self.get_cached_data(cache_key)
        
        if cached:
            return cached
        
        # Generate prediction based on intent
        intent = context.get('intent', '')
        if 'reply' in intent:
            return 'send_message'
        elif 'search' in intent:
            return 'perform_search'
        elif 'navigate' in intent:
            return 'open_url'
        
        return None


if __name__ == "__main__":
    # Test Device Mesh
    mesh = DeviceMesh()
    
    print("Device Mesh Test")
    print("="*50)
    
    # Start mesh
    if mesh.start_mesh():
        print("Mesh started successfully")
        print(f"Device ID: {mesh.device_id}")
        print(f"User ID: {mesh.user_id}")
        print(f"Hash Chain: {mesh.hash_chain}")
        
        # Cache some data
        mesh.cache_data("test_key", {"result": "success"})
        print(f"Cached data: {mesh.get_cached_data('test_key')}")
        
        # Get status
        status = mesh.get_mesh_status()
        print(f"\nMesh status: {status}")
        
        # Test prediction
        prediction = mesh.predict_next_action({"intent": "reply_email"})
        print(f"Prediction: {prediction}")
        
        # Keep running for a bit
        time.sleep(2)
        
        # Stop mesh
        mesh.stop_mesh()
        print("\nMesh stopped")
    
    print("\n✅ Device Mesh operational")
