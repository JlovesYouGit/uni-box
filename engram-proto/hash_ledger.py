#!/usr/bin/env python3
"""
Global Hash Ledger - Rolling hash chain system
Manages global hash chain for network coordination
"""

import hashlib
import json
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class HashBlock:
    """Represents a block in the hash chain"""
    parent_hash: str
    session_count: int
    total_data_volume: int
    timestamp: float
    devices: List[str]
    block_hash: str


class HashLedger:
    """
    Global hash ledger system
    
    Key Features:
    - Rolling hash chain
    - Session tracking
    - Device registration
    - Data volume tracking
    """
    
    def __init__(self):
        self.chain: List[HashBlock] = []
        self.devices: Dict[str, Dict[str, any]] = {}
        self._initialize_genesis_block()
        
    def _initialize_genesis_block(self) -> None:
        """Initialize genesis block"""
        genesis = HashBlock(
            parent_hash="0" * 64,
            session_count=0,
            total_data_volume=0,
            timestamp=time.time(),
            devices=[],
            block_hash=self._calculate_block_hash("0" * 64, 0, 0, time.time(), [])
        )
        self.chain.append(genesis)
    
    def _calculate_block_hash(self, parent_hash: str, session_count: int, 
                              total_data_volume: int, timestamp: float, 
                              devices: List[str]) -> str:
        """Calculate block hash"""
        data = f"{parent_hash}{session_count}{total_data_volume}{timestamp}{','.join(sorted(devices))}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def add_block(self, session_count: int, total_data_volume: int, devices: List[str]) -> HashBlock:
        """
        Add new block to chain
        
        Args:
            session_count: Number of sessions
            total_data_volume: Total data volume
            devices: List of device IDs
            
        Returns:
            New block
        """
        parent = self.chain[-1]
        
        new_block = HashBlock(
            parent_hash=parent.block_hash,
            session_count=session_count,
            total_data_volume=total_data_volume,
            timestamp=time.time(),
            devices=devices,
            block_hash=self._calculate_block_hash(
                parent.block_hash, session_count, total_data_volume, time.time(), devices
            )
        )
        
        self.chain.append(new_block)
        return new_block
    
    def register_device(self, device_id: str, metadata: Dict[str, any] = None) -> None:
        """
        Register device
        
        Args:
            device_id: Device identifier
            metadata: Device metadata
        """
        self.devices[device_id] = {
            "registered_at": time.time(),
            "metadata": metadata or {}
        }
    
    def get_chain_length(self) -> int:
        """Get chain length"""
        return len(self.chain)
    
    def get_latest_block(self) -> Optional[HashBlock]:
        """Get latest block"""
        return self.chain[-1] if self.chain else None
    
    def verify_chain(self) -> bool:
        """
        Verify chain integrity
        
        Returns:
            True if chain is valid
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            parent = self.chain[i - 1]
            
            if current.parent_hash != parent.block_hash:
                return False
            
            # Recalculate hash
            calculated_hash = self._calculate_block_hash(
                current.parent_hash, current.session_count,
                current.total_data_volume, current.timestamp, current.devices
            )
            
            if calculated_hash != current.block_hash:
                return False
        
        return True
    
    def get_equilibrium_ratio(self) -> float:
        """
        Calculate equilibrium ratio
        
        Returns:
            Equilibrium ratio (sessions / capacity)
        """
        latest = self.get_latest_block()
        if not latest:
            return 0.0
        
        # Assume capacity of 1.57e12 as per requirements
        capacity = 1.57e12
        return latest.session_count / capacity
    
    def export_chain(self) -> List[Dict[str, any]]:
        """
        Export chain to dictionary
        
        Returns:
            List of block dictionaries
        """
        return [asdict(block) for block in self.chain]


if __name__ == "__main__":
    # Test Hash Ledger
    ledger = HashLedger()
    
    print("Hash Ledger Test")
    print("="*50)
    
    # Register devices
    ledger.register_device("device1", {"type": "mobile"})
    ledger.register_device("device2", {"type": "desktop"})
    
    # Add blocks
    block1 = ledger.add_block(100, 1000, ["device1", "device2"])
    print(f"Block 1 hash: {block1.block_hash[:16]}...")
    
    block2 = ledger.add_block(200, 2500, ["device1", "device2", "device3"])
    print(f"Block 2 hash: {block2.block_hash[:16]}...")
    
    # Verify chain
    is_valid = ledger.verify_chain()
    print(f"\nChain valid: {is_valid}")
    
    # Get equilibrium ratio
    ratio = ledger.get_equilibrium_ratio()
    print(f"Equilibrium ratio: {ratio:.2e}")
    
    # Export chain
    exported = ledger.export_chain()
    print(f"\nExported {len(exported)} blocks")
    
    print("\n✅ Hash Ledger operational")
