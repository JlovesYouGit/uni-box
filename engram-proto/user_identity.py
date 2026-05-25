#!/usr/bin/env python3
"""
User Identity System - Fingerprint+intent+device ring
Manages user identity across devices
"""

import hashlib
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class UserIdentity:
    """Represents user identity"""
    user_id: str
    fingerprint: str
    intent_graph: Dict[str, float]
    device_ring: List[str]
    created_at: float
    updated_at: float


class UserIdentitySystem:
    """
    User identity management system
    
    Key Features:
    - Fingerprint-based identity
    - Intent graph integration
    - Device ring management
    - Identity verification
    """
    
    def __init__(self):
        self.identities: Dict[str, UserIdentity] = {}
        
    def create_identity(self, user_id: str, device_id: str, intent_graph: Dict[str, float] = None) -> UserIdentity:
        """
        Create user identity
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            intent_graph: Intent frequency graph
            
        Returns:
            UserIdentity object
        """
        # Generate fingerprint
        fingerprint = self._generate_fingerprint(user_id, device_id)
        
        identity = UserIdentity(
            user_id=user_id,
            fingerprint=fingerprint,
            intent_graph=intent_graph or {},
            device_ring=[device_id],
            created_at=time.time(),
            updated_at=time.time()
        )
        
        self.identities[user_id] = identity
        return identity
    
    def add_device_to_ring(self, user_id: str, device_id: str) -> bool:
        """
        Add device to user's device ring
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            
        Returns:
            True if successful
        """
        if user_id not in self.identities:
            return False
        
        if device_id not in self.identities[user_id].device_ring:
            self.identities[user_id].device_ring.append(device_id)
            self.identities[user_id].updated_at = time.time()
            return True
        
        return False
    
    def remove_device_from_ring(self, user_id: str, device_id: str) -> bool:
        """
        Remove device from user's device ring
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            
        Returns:
            True if successful
        """
        if user_id not in self.identities:
            return False
        
        if device_id in self.identities[user_id].device_ring:
            self.identities[user_id].device_ring.remove(device_id)
            self.identities[user_id].updated_at = time.time()
            return True
        
        return False
    
    def update_intent_graph(self, user_id: str, intent: str, frequency: float = 1.0) -> bool:
        """
        Update user's intent graph
        
        Args:
            user_id: User identifier
            intent: Intent string
            frequency: Frequency weight
            
        Returns:
            True if successful
        """
        if user_id not in self.identities:
            return False
        
        current = self.identities[user_id].intent_graph.get(intent, 0.0)
        self.identities[user_id].intent_graph[intent] = current + frequency
        self.identities[user_id].updated_at = time.time()
        return True
    
    def get_identity(self, user_id: str) -> Optional[UserIdentity]:
        """
        Get user identity
        
        Args:
            user_id: User identifier
            
        Returns:
            UserIdentity or None
        """
        return self.identities.get(user_id)
    
    def verify_identity(self, user_id: str, fingerprint: str) -> bool:
        """
        Verify user identity
        
        Args:
            user_id: User identifier
            fingerprint: Fingerprint to verify
            
        Returns:
            True if fingerprint matches
        """
        if user_id not in self.identities:
            return False
        
        return self.identities[user_id].fingerprint == fingerprint
    
    def _generate_fingerprint(self, user_id: str, device_id: str) -> str:
        """
        Generate identity fingerprint
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            
        Returns:
            Fingerprint hash
        """
        data = f"{user_id}:{device_id}:{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def get_top_intents(self, user_id: str, top_n: int = 5) -> List[tuple]:
        """
        Get top intents for user
        
        Args:
            user_id: User identifier
            top_n: Number of top intents
            
        Returns:
            List of (intent, frequency) tuples
        """
        if user_id not in self.identities:
            return []
        
        intent_graph = self.identities[user_id].intent_graph
        sorted_intents = sorted(intent_graph.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_intents[:top_n]
    
    def get_device_ring(self, user_id: str) -> List[str]:
        """
        Get user's device ring
        
        Args:
            user_id: User identifier
            
        Returns:
            List of device IDs
        """
        if user_id not in self.identities:
            return []
        
        return self.identities[user_id].device_ring.copy()
    
    def export_identity(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Export identity data
        
        Args:
            user_id: User identifier
            
        Returns:
            Identity dictionary
        """
        identity = self.get_identity(user_id)
        if identity:
            return asdict(identity)
        return None
    
    def sync_identity(self, user_id: str, source_device: str, target_device: str) -> bool:
        """
        Sync identity to new device
        
        Args:
            user_id: User identifier
            source_device: Source device ID
            target_device: Target device ID
            
        Returns:
            True if successful
        """
        if user_id not in self.identities:
            return False
        
        # Add target device to ring
        self.add_device_to_ring(user_id, target_device)
        
        # Regenerate fingerprint with new device
        self.identities[user_id].fingerprint = self._generate_fingerprint(user_id, target_device)
        self.identities[user_id].updated_at = time.time()
        
        return True


if __name__ == "__main__":
    # Test User Identity System
    system = UserIdentitySystem()
    
    print("User Identity System Test")
    print("="*50)
    
    # Create identity
    identity = system.create_identity("user123", "device1", {"send_message": 5.0, "search": 3.0})
    print(f"Created identity: {identity.user_id}")
    print(f"Fingerprint: {identity.fingerprint[:16]}...")
    
    # Add devices to ring
    system.add_device_to_ring("user123", "device2")
    system.add_device_to_ring("user123", "device3")
    
    # Get device ring
    ring = system.get_device_ring("user123")
    print(f"\nDevice ring: {ring}")
    
    # Update intent graph
    system.update_intent_graph("user123", "navigate", 2.0)
    
    # Get top intents
    top_intents = system.get_top_intents("user123")
    print(f"\nTop intents: {top_intents}")
    
    # Verify identity
    is_valid = system.verify_identity("user123", identity.fingerprint)
    print(f"\nVerification: {is_valid}")
    
    # Sync to new device
    system.sync_identity("user123", "device1", "device4")
    updated_ring = system.get_device_ring("user123")
    print(f"Updated ring: {updated_ring}")
    
    print("\n✅ User Identity System operational")
