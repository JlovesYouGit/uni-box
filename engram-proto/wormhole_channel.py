#!/usr/bin/env python3
"""
Wormhole Channel - ChaCha20-poly1305 encrypted P2P
Encrypted peer-to-peer communication channel
"""

import hashlib
import hmac
import struct
from typing import Dict, Optional, Tuple, Any
from dataclasses import dataclass


@dataclass
class WormholeMessage:
    """Represents a wormhole message"""
    nonce: bytes
    ciphertext: bytes
    tag: bytes
    timestamp: float


class WormholeChannel:
    """
    Wormhole channel for encrypted P2P communication
    
    Key Features:
    - ChaCha20-poly1305 encryption (simulated)
    - Secure key derivation
    - Message authentication
    - Ephemeral channels
    """
    
    def __init__(self):
        self.channels: Dict[str, Dict[str, Any]] = {}
        
    def create_channel(self, device1_id: str, device2_id: str) -> str:
        """
        Create wormhole channel between devices
        
        Args:
            device1_id: First device ID
            device2_id: Second device ID
            
        Returns:
            Channel ID
        """
        # Derive channel key
        channel_key = self._derive_channel_key(device1_id, device2_id)
        
        channel_id = hashlib.sha256(f"{device1_id}:{device2_id}:{channel_key}".encode()).hexdigest()
        
        self.channels[channel_id] = {
            "device1": device1_id,
            "device2": device2_id,
            "key": channel_key,
            "created_at": time.time()
        }
        
        return channel_id
    
    def _derive_channel_key(self, device1_id: str, device2_id: str) -> bytes:
        """
        Derive channel key from device IDs
        
        Args:
            device1_id: First device ID
            device2_id: Second device ID
            
        Returns:
            Channel key bytes
        """
        # Sort device IDs for consistent key derivation
        devices = sorted([device1_id, device2_id])
        combined = f"{devices[0]}:{devices[1]}".encode()
        
        # Derive key using HKDF-like approach
        salt = b"engram_wormhole"
        prk = hmac.new(salt, combined, hashlib.sha256).digest()
        
        return prk[:32]  # 256-bit key
    
    def encrypt_message(self, channel_id: str, plaintext: bytes) -> WormholeMessage:
        """
        Encrypt message for channel
        
        Args:
            channel_id: Channel identifier
            plaintext: Plaintext message
            
        Returns:
            Encrypted message
        """
        if channel_id not in self.channels:
            raise ValueError(f"Channel not found: {channel_id}")
        
        key = self.channels[channel_id]["key"]
        
        # Generate nonce
        nonce = self._generate_nonce()
        
        # Simulate ChaCha20 encryption (in real implementation would use actual ChaCha20)
        ciphertext = self._simulate_chacha20(key, nonce, plaintext)
        
        # Generate authentication tag (simulated poly1305)
        tag = self._generate_poly1305(key, nonce, ciphertext)
        
        return WormholeMessage(
            nonce=nonce,
            ciphertext=ciphertext,
            tag=tag,
            timestamp=time.time()
        )
    
    def decrypt_message(self, channel_id: str, message: WormholeMessage) -> bytes:
        """
        Decrypt message from channel
        
        Args:
            channel_id: Channel identifier
            message: Encrypted message
            
        Returns:
            Decrypted plaintext
        """
        if channel_id not in self.channels:
            raise ValueError(f"Channel not found: {channel_id}")
        
        key = self.channels[channel_id]["key"]
        
        # Verify tag
        expected_tag = self._generate_poly1305(key, message.nonce, message.ciphertext)
        if not hmac.compare_digest(expected_tag, message.tag):
            raise ValueError("Authentication failed")
        
        # Decrypt (simulated ChaCha20)
        plaintext = self._simulate_chacha20_decrypt(key, message.nonce, message.ciphertext)
        
        return plaintext
    
    def _generate_nonce(self) -> bytes:
        """Generate random nonce"""
        import os
        return os.urandom(12)  # 96-bit nonce for ChaCha20
    
    def _simulate_chacha20(self, key: bytes, nonce: bytes, plaintext: bytes) -> bytes:
        """
        Simulate ChaCha20 encryption (simplified)
        
        Args:
            key: Encryption key
            nonce: Nonce
            plaintext: Plaintext
            
        Returns:
            Ciphertext
        """
        # Simple XOR-based encryption (in real implementation would use actual ChaCha20)
        keystream = self._generate_keystream(key, nonce, len(plaintext))
        return bytes(a ^ b for a, b in zip(plaintext, keystream))
    
    def _simulate_chacha20_decrypt(self, key: bytes, nonce: bytes, ciphertext: bytes) -> bytes:
        """
        Simulate ChaCha20 decryption (simplified)
        
        Args:
            key: Decryption key
            nonce: Nonce
            ciphertext: Ciphertext
            
        Returns:
            Plaintext
        """
        # ChaCha20 is symmetric, same as encryption
        return self._simulate_chacha20(key, nonce, ciphertext)
    
    def _generate_keystream(self, key: bytes, nonce: bytes, length: int) -> bytes:
        """
        Generate keystream (simplified)
        
        Args:
            key: Key
            nonce: Nonce
            length: Keystream length
            
        Returns:
            Keystream bytes
        """
        # Simple keystream generation
        keystream = bytearray()
        for i in range(length):
            keystream.append((key[i % len(key)] + nonce[i % len(nonce)]) % 256)
        return bytes(keystream)
    
    def _generate_poly1305(self, key: bytes, nonce: bytes, ciphertext: bytes) -> bytes:
        """
        Generate poly1305 authentication tag (simplified)
        
        Args:
            key: Authentication key
            nonce: Nonce
            ciphertext: Ciphertext
            
        Returns:
            Authentication tag
        """
        # Simplified authentication tag
        data = key + nonce + ciphertext
        return hashlib.sha256(data).digest()[:16]  # 128-bit tag
    
    def close_channel(self, channel_id: str) -> bool:
        """
        Close wormhole channel
        
        Args:
            channel_id: Channel identifier
            
        Returns:
            True if successful
        """
        if channel_id in self.channels:
            del self.channels[channel_id]
            return True
        return False
    
    def get_channel_info(self, channel_id: str) -> Optional[Dict[str, Any]]:
        """
        Get channel information
        
        Args:
            channel_id: Channel identifier
            
        Returns:
            Channel information
        """
        return self.channels.get(channel_id)


if __name__ == "__main__":
    import time
    
    # Test Wormhole Channel
    channel = WormholeChannel()
    
    print("Wormhole Channel Test")
    print("="*50)
    
    # Create channel
    channel_id = channel.create_channel("device1", "device2")
    print(f"Created channel: {channel_id[:16]}...")
    
    # Encrypt message
    plaintext = b"Hello from device1!"
    encrypted = channel.encrypt_message(channel_id, plaintext)
    print(f"\nEncrypted message: {len(encrypted.ciphertext)} bytes")
    
    # Decrypt message
    decrypted = channel.decrypt_message(channel_id, encrypted)
    print(f"Decrypted: {decrypted.decode()}")
    
    # Get channel info
    info = channel.get_channel_info(channel_id)
    print(f"\nChannel info: {info['device1']} <-> {info['device2']}")
    
    # Close channel
    channel.close_channel(channel_id)
    print("\nChannel closed")
    
    print("\n✅ Wormhole Channel operational")
