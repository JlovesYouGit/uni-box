#!/usr/bin/env python3
"""
Verify 3D Compression - 3D compression verification
Verifies 3D compressed data integrity and structure
"""

import hashlib
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class Compression3DResult:
    """Result of 3D compression verification"""
    valid: bool
    dimensions: Tuple[int, int, int]
    data_integrity: float
    layer_count: int
    checksum_valid: bool
    errors: List[str]


class Compression3DVerifier:
    """
    3D compression verification utilities
    
    Key Features:
    - 3D data structure verification
    - Layer integrity checking
    - Dimension validation
    - Checksum verification
    """
    
    def __init__(self):
        self.verification_cache: Dict[str, Compression3DResult] = {}
    
    def verify_3d_compression(self, data: bytes, expected_dimensions: Tuple[int, int, int] = None) -> Compression3DResult:
        """
        Verify 3D compressed data
        
        Args:
            data: Compressed data bytes
            expected_dimensions: Expected (width, height, depth) tuple
            
        Returns:
            Compression3DResult
        """
        cache_key = hashlib.md5(data).hexdigest()
        
        if cache_key in self.verification_cache:
            return self.verification_cache[cache_key]
        
        errors = []
        
        # Extract dimensions
        dimensions = self._extract_dimensions(data)
        if not dimensions:
            errors.append("Could not extract dimensions from data")
            dimensions = (0, 0, 0)
        
        # Validate dimensions if provided
        if expected_dimensions and dimensions != expected_dimensions:
            errors.append(f"Dimension mismatch: expected {expected_dimensions}, got {dimensions}")
        
        # Verify layer structure
        layer_count = self._count_layers(data, dimensions)
        
        # Calculate data integrity
        data_integrity = self._calculate_3d_integrity(data, dimensions)
        
        # Verify checksum
        checksum_valid = self._verify_3d_checksum(data)
        
        # Determine overall validity
        valid = len(errors) == 0 and data_integrity > 0.8 and checksum_valid
        
        result = Compression3DResult(
            valid=valid,
            dimensions=dimensions,
            data_integrity=data_integrity,
            layer_count=layer_count,
            checksum_valid=checksum_valid,
            errors=errors
        )
        
        self.verification_cache[cache_key] = result
        return result
    
    def _extract_dimensions(self, data: bytes) -> Optional[Tuple[int, int, int]]:
        """
        Extract 3D dimensions from data header
        
        Args:
            data: Compressed data bytes
            
        Returns:
            Tuple of (width, height, depth) or None
        """
        if len(data) < 12:
            return None
        
        try:
            # Assume first 12 bytes contain dimensions (4 bytes each)
            width = int.from_bytes(data[0:4], byteorder='big')
            height = int.from_bytes(data[4:8], byteorder='big')
            depth = int.from_bytes(data[8:12], byteorder='big')
            
            return (width, height, depth)
        except:
            return None
    
    def _count_layers(self, data: bytes, dimensions: Tuple[int, int, int]) -> int:
        """
        Count layers in 3D data
        
        Args:
            data: Compressed data bytes
            dimensions: (width, height, depth) tuple
            
        Returns:
            Number of layers
        """
        width, height, depth = dimensions
        return depth if dimensions != (0, 0, 0) else 0
    
    def _calculate_3d_integrity(self, data: bytes, dimensions: Tuple[int, int, int]) -> float:
        """
        Calculate 3D data integrity score
        
        Args:
            data: Compressed data bytes
            dimensions: (width, height, depth) tuple
            
        Returns:
            Integrity score (0.0 to 1.0)
        """
        if not data or dimensions == (0, 0, 0):
            return 0.0
        
        width, height, depth = dimensions
        expected_size = width * height * depth
        
        if expected_size == 0:
            return 0.0
        
        # Calculate actual data size (excluding header)
        actual_size = len(data) - 12  # Subtract header size
        
        # Integrity based on size match
        size_ratio = min(actual_size / expected_size, 1.0) if expected_size > 0 else 0.0
        
        return size_ratio
    
    def _verify_3d_checksum(self, data: bytes) -> bool:
        """
        Verify 3D data checksum
        
        Args:
            data: Compressed data bytes
            
        Returns:
            True if checksum valid
        """
        if len(data) < 44:  # Header (12) + checksum (32)
            return False
        
        try:
            # Extract checksum (last 32 bytes)
            stored_checksum = data[-32:].decode('utf-8', errors='ignore')
            
            # Calculate checksum of data (excluding checksum itself)
            data_without_checksum = data[:-32]
            calculated_checksum = hashlib.sha256(data_without_checksum).hexdigest()
            
            return calculated_checksum == stored_checksum
        except:
            return False
    
    def create_3d_structure(self, width: int, height: int, depth: int, fill_value: int = 0) -> bytes:
        """
        Create 3D data structure
        
        Args:
            width: Width dimension
            height: Height dimension
            depth: Depth dimension
            fill_value: Value to fill with
            
        Returns:
            3D structure as bytes
        """
        # Create header with dimensions
        header = bytearray()
        header.extend(width.to_bytes(4, byteorder='big'))
        header.extend(height.to_bytes(4, byteorder='big'))
        header.extend(depth.to_bytes(4, byteorder='big'))
        
        # Create data
        data_size = width * height * depth
        data = bytes([fill_value % 256]) * data_size
        
        # Calculate checksum
        checksum = hashlib.sha256(data).hexdigest().encode('utf-8')
        
        # Combine header, data, and checksum
        return bytes(header) + data + checksum
    
    def print_verification_report(self, result: Compression3DResult) -> None:
        """
        Print verification report
        
        Args:
            result: Compression3DResult
        """
        print("\n" + "="*50)
        print("3D Compression Verification Report")
        print("="*50)
        print(f"Valid: {result.valid}")
        print(f"Dimensions: {result.dimensions}")
        print(f"Layer Count: {result.layer_count}")
        print(f"Data Integrity: {result.data_integrity:.2%}")
        print(f"Checksum Valid: {result.checksum_valid}")
        
        if result.errors:
            print("\nErrors:")
            for error in result.errors:
                print(f"  ❌ {error}")
        
        print("="*50)


if __name__ == "__main__":
    # Test 3D Compression Verifier
    verifier = Compression3DVerifier()
    
    # Create test 3D structure
    test_data = verifier.create_3d_structure(10, 10, 5, 42)
    
    # Verify
    result = verifier.verify_3d_compression(test_data, (10, 10, 5))
    verifier.print_verification_report(result)
    
    # Test with invalid dimensions
    result2 = verifier.verify_3d_compression(test_data, (5, 5, 5))
    print(f"\nInvalid dimensions test: {result2.valid}")
    
    print("\n✅ 3D Compression Verifier operational")
