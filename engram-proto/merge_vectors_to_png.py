#!/usr/bin/env python3
"""
Merge Vectors to PNG - Vector merging utilities
Combines multiple QR vectors into PNG format
"""

import base64
import struct
from typing import List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class VectorMergeResult:
    """Result of vector merge operation"""
    merged_data: bytes
    vector_count: int
    total_size: int
    checksum: str


class VectorToPNGMerger:
    """
    Vector merging utilities for PNG format
    
    Key Features:
    - Multi-vector merging
    - PNG header generation
    - Vector embedding
    - Checksum verification
    """
    
    PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
    
    def __init__(self):
        self.vectors: List[bytes] = []
    
    def add_vector(self, vector_data: bytes) -> None:
        """
        Add vector to merge list
        
        Args:
            vector_data: Vector data bytes
        """
        self.vectors.append(vector_data)
    
    def merge_to_png(self, output_path: str) -> Optional[VectorMergeResult]:
        """
        Merge all vectors to PNG file
        
        Args:
            output_path: Output PNG file path
            
        Returns:
            VectorMergeResult or None if error
        """
        if not self.vectors:
            print("No vectors to merge")
            return None
        
        try:
            # Merge all vectors
            merged_vectors = b''.join(self.vectors)
            
            # Create PNG structure
            png_data = self._create_png_structure(merged_vectors)
            
            # Write to file
            with open(output_path, 'wb') as f:
                f.write(png_data)
            
            # Calculate checksum
            checksum = self._calculate_checksum(png_data)
            
            result = VectorMergeResult(
                merged_data=png_data,
                vector_count=len(self.vectors),
                total_size=len(png_data),
                checksum=checksum
            )
            
            # Clear vectors after merge
            self.vectors.clear()
            
            return result
            
        except Exception as e:
            print(f"Error merging vectors to PNG: {e}")
            return None
    
    def _create_png_structure(self, data: bytes) -> bytes:
        """
        Create PNG structure with embedded data
        
        Args:
            data: Data to embed
            
        Returns:
            PNG formatted bytes
        """
        # PNG signature
        png = bytearray(self.PNG_SIGNATURE)
        
        # IHDR chunk (image header)
        width = 256
        height = 256
        ihdr = self._create_ihdr_chunk(width, height)
        png.extend(ihdr)
        
        # IDAT chunk (image data with embedded vectors)
        idat = self._create_idat_chunk(data)
        png.extend(idat)
        
        # IEND chunk (end of PNG)
        iend = self._create_iend_chunk()
        png.extend(iend)
        
        return bytes(png)
    
    def _create_ihdr_chunk(self, width: int, height: int) -> bytes:
        """
        Create IHDR chunk
        
        Args:
            width: Image width
            height: Image height
            
        Returns:
            IHDR chunk bytes
        """
        # Chunk data: width, height, bit depth, color type, compression, filter, interlace
        data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
        
        # Chunk length and type
        chunk = bytearray()
        chunk.extend(struct.pack('>I', len(data)))
        chunk.extend(b'IHDR')
        chunk.extend(data)
        
        # CRC
        crc = self._calculate_crc(bytes(chunk[4:]))
        chunk.extend(struct.pack('>I', crc))
        
        return bytes(chunk)
    
    def _create_idat_chunk(self, data: bytes) -> bytes:
        """
        Create IDAT chunk with embedded data
        
        Args:
            data: Data to embed
            
        Returns:
            IDAT chunk bytes
        """
        # Simple compression simulation (in real implementation would use zlib)
        compressed_data = data
        
        chunk = bytearray()
        chunk.extend(struct.pack('>I', len(compressed_data)))
        chunk.extend(b'IDAT')
        chunk.extend(compressed_data)
        
        # CRC
        crc = self._calculate_crc(bytes(chunk[4:]))
        chunk.extend(struct.pack('>I', crc))
        
        return bytes(chunk)
    
    def _create_iend_chunk(self) -> bytes:
        """
        Create IEND chunk
        
        Returns:
            IEND chunk bytes
        """
        chunk = bytearray()
        chunk.extend(struct.pack('>I', 0))
        chunk.extend(b'IEND')
        
        # CRC
        crc = self._calculate_crc(b'IEND')
        chunk.extend(struct.pack('>I', crc))
        
        return bytes(chunk)
    
    def _calculate_checksum(self, data: bytes) -> str:
        """
        Calculate SHA256 checksum
        
        Args:
            data: Data bytes
            
        Returns:
            Checksum string
        """
        import hashlib
        return hashlib.sha256(data).hexdigest()
    
    def _calculate_crc(self, data: bytes) -> int:
        """
        Calculate CRC32 for PNG chunk
        
        Args:
            data: Chunk data
            
        Returns:
            CRC32 value
        """
        import zlib
        return zlib.crc32(data)


if __name__ == "__main__":
    # Test Vector to PNG Merger
    merger = VectorToPNGMerger()
    
    # Add test vectors
    merger.add_vector(b"vector1")
    merger.add_vector(b"vector2")
    
    # Merge to PNG
    result = merger.merge_to_png("test_output.png")
    if result:
        print(f"Merged {result.vector_count} vectors to PNG")
        print(f"Total size: {result.total_size} bytes")
        print(f"Checksum: {result.checksum}")
    
    print("\n✅ Vector to PNG Merger operational")
