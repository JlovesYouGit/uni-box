#!/usr/bin/env python3
"""
Hash Verification - Hash verification utilities for data integrity
Provides MD5, SHA256, and other hash verification functions
"""

import hashlib
from typing import Optional, Dict, Any
from pathlib import Path


class HashVerifier:
    """
    Hash verification utilities
    
    Key Features:
    - MD5 verification
    - SHA256 verification
    - File hash calculation
    - Data integrity checking
    """
    
    @staticmethod
    def calculate_md5(data: bytes) -> str:
        """
        Calculate MD5 hash of data
        
        Args:
            data: Input data bytes
            
        Returns:
            MD5 hash string
        """
        return hashlib.md5(data).hexdigest()
    
    @staticmethod
    def calculate_sha256(data: bytes) -> str:
        """
        Calculate SHA256 hash of data
        
        Args:
            data: Input data bytes
            
        Returns:
            SHA256 hash string
        """
        return hashlib.sha256(data).hexdigest()
    
    @staticmethod
    def calculate_sha1(data: bytes) -> str:
        """
        Calculate SHA1 hash of data
        
        Args:
            data: Input data bytes
            
        Returns:
            SHA1 hash string
        """
        return hashlib.sha1(data).hexdigest()
    
    @staticmethod
    def verify_md5(data: bytes, expected_hash: str) -> bool:
        """
        Verify MD5 hash of data
        
        Args:
            data: Input data bytes
            expected_hash: Expected MD5 hash
            
        Returns:
            True if hash matches
        """
        return HashVerifier.calculate_md5(data) == expected_hash
    
    @staticmethod
    def verify_sha256(data: bytes, expected_hash: str) -> bool:
        """
        Verify SHA256 hash of data
        
        Args:
            data: Input data bytes
            expected_hash: Expected SHA256 hash
            
        Returns:
            True if hash matches
        """
        return HashVerifier.calculate_sha256(data) == expected_hash
    
    @staticmethod
    def calculate_file_hash(file_path: str, algorithm: str = 'sha256') -> Optional[str]:
        """
        Calculate hash of file
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm (md5, sha256, sha1)
            
        Returns:
            Hash string or None if error
        """
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            if algorithm == 'md5':
                return HashVerifier.calculate_md5(data)
            elif algorithm == 'sha256':
                return HashVerifier.calculate_sha256(data)
            elif algorithm == 'sha1':
                return HashVerifier.calculate_sha1(data)
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
        except Exception as e:
            print(f"Error calculating file hash: {e}")
            return None
    
    @staticmethod
    def verify_file_hash(file_path: str, expected_hash: str, algorithm: str = 'sha256') -> bool:
        """
        Verify hash of file
        
        Args:
            file_path: Path to file
            expected_hash: Expected hash
            algorithm: Hash algorithm
            
        Returns:
            True if hash matches
        """
        calculated = HashVerifier.calculate_file_hash(file_path, algorithm)
        return calculated == expected_hash if calculated else False
    
    @staticmethod
    def calculate_string_hash(text: str, algorithm: str = 'sha256') -> str:
        """
        Calculate hash of string
        
        Args:
            text: Input string
            algorithm: Hash algorithm
            
        Returns:
            Hash string
        """
        data = text.encode('utf-8')
        
        if algorithm == 'md5':
            return HashVerifier.calculate_md5(data)
        elif algorithm == 'sha256':
            return HashVerifier.calculate_sha256(data)
        elif algorithm == 'sha1':
            return HashVerifier.calculate_sha1(data)
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")


if __name__ == "__main__":
    # Test Hash Verifier
    verifier = HashVerifier()
    
    # Test data hashes
    data = b"Hello, World!"
    md5_hash = verifier.calculate_md5(data)
    sha256_hash = verifier.calculate_sha256(data)
    sha1_hash = verifier.calculate_sha1(data)
    
    print(f"MD5: {md5_hash}")
    print(f"SHA256: {sha256_hash}")
    print(f"SHA1: {sha1_hash}")
    
    # Test verification
    md5_valid = verifier.verify_md5(data, md5_hash)
    print(f"MD5 verification: {md5_valid}")
    
    # Test string hash
    string_hash = verifier.calculate_string_hash("test")
    print(f"String hash: {string_hash}")
    
    print("\n✅ Hash Verifier operational")
