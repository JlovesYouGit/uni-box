#!/usr/bin/env python3
"""
Simple Merge - Basic merging functions for QR vector data
Provides utilities for combining data streams and vectors
"""

from typing import List, Tuple, Optional
import hashlib


class SimpleMerger:
    """
    Simple merging functions for QR vector data
    
    Key Features:
    - Byte stream merging
    - Vector combination
    - Checksum verification
    - Data reconstruction
    """
    
    @staticmethod
    def merge_bytes(data_streams: List[bytes]) -> bytes:
        """
        Merge multiple byte streams
        
        Args:
            data_streams: List of byte streams
            
        Returns:
            Merged byte stream
        """
        return b''.join(data_streams)
    
    @staticmethod
    def merge_alternating(data1: bytes, data2: bytes) -> bytes:
        """
        Merge two byte streams by alternating bytes
        
        Args:
            data1: First byte stream
            data2: Second byte stream
            
        Returns:
            Alternating merged byte stream
        """
        result = bytearray()
        max_len = max(len(data1), len(data2))
        
        for i in range(max_len):
            if i < len(data1):
                result.append(data1[i])
            if i < len(data2):
                result.append(data2[i])
                
        return bytes(result)
    
    @staticmethod
    def merge_with_checksum(data_streams: List[bytes]) -> Tuple[bytes, str]:
        """
        Merge data streams and calculate checksum
        
        Args:
            data_streams: List of byte streams
            
        Returns:
            Tuple of (merged data, checksum)
        """
        merged = SimpleMerger.merge_bytes(data_streams)
        checksum = hashlib.sha256(merged).hexdigest()
        return merged, checksum
    
    @staticmethod
    def split_data(data: bytes, num_parts: int) -> List[bytes]:
        """
        Split data into equal parts
        
        Args:
            data: Input data
            num_parts: Number of parts
            
        Returns:
            List of data parts
        """
        if num_parts <= 0:
            return []
        
        part_size = len(data) // num_parts
        parts = []
        
        for i in range(num_parts):
            start = i * part_size
            end = start + part_size if i < num_parts - 1 else len(data)
            parts.append(data[start:end])
            
        return parts
    
    @staticmethod
    def verify_merged_data(original_parts: List[bytes], merged: bytes) -> bool:
        """
        Verify merged data matches original parts
        
        Args:
            original_parts: Original data parts
            merged: Merged data
            
        Returns:
            True if verification passes
        """
        reconstructed = SimpleMerger.merge_bytes(original_parts)
        return reconstructed == merged


if __name__ == "__main__":
    # Test Simple Merger
    merger = SimpleMerger()
    
    # Test merge bytes
    streams = [b"Hello", b" ", b"World"]
    merged = merger.merge_bytes(streams)
    print(f"Merged: {merged}")
    
    # Test alternating merge
    alt_merged = merger.merge_alternating(b"ABC", b"123")
    print(f"Alternating merged: {alt_merged}")
    
    # Test split data
    data = b"HelloWorld"
    parts = merger.split_data(data, 2)
    print(f"Split parts: {parts}")
    
    # Test verify
    verified = merger.verify_merged_data(parts, data)
    print(f"Verification: {verified}")
    
    print("\n✅ Simple Merge operational")
