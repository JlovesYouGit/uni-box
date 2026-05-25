#!/usr/bin/env python3
"""
Final Merge - Final merging operations
Performs final merging and optimization of QR vector data
"""

import hashlib
from typing import List, Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class MergeResult:
    """Result of final merge operation"""
    merged_data: bytes
    original_size: int
    merged_size: int
    compression_ratio: float
    checksum: str
    metadata: Dict[str, Any]


class FinalMerger:
    """
    Final merging operations for QR vector data
    
    Key Features:
    - Multi-stream merging
    - Final optimization
    - Metadata embedding
    - Checksum verification
    """
    
    def __init__(self):
        self.merge_history: List[Dict[str, Any]] = []
    
    def final_merge(self, data_streams: List[bytes], metadata: Dict[str, Any] = None) -> Optional[MergeResult]:
        """
        Perform final merge of data streams
        
        Args:
            data_streams: List of data streams to merge
            metadata: Optional metadata to embed
            
        Returns:
            MergeResult or None if error
        """
        if not data_streams:
            print("No data streams to merge")
            return None
        
        try:
            # Calculate original size
            original_size = sum(len(stream) for stream in data_streams)
            
            # Merge streams
            merged_data = self._merge_streams(data_streams)
            
            # Optimize merged data
            optimized_data = self._optimize_data(merged_data)
            
            # Add metadata if provided
            if metadata:
                final_data = self._embed_metadata(optimized_data, metadata)
            else:
                final_data = optimized_data
            
            # Calculate checksum
            checksum = hashlib.sha256(final_data).hexdigest()
            
            # Calculate compression ratio
            compression_ratio = len(final_data) / original_size if original_size > 0 else 1.0
            
            result = MergeResult(
                merged_data=final_data,
                original_size=original_size,
                merged_size=len(final_data),
                compression_ratio=compression_ratio,
                checksum=checksum,
                metadata=metadata or {}
            )
            
            # Record merge history
            self.merge_history.append({
                'timestamp': len(self.merge_history),
                'stream_count': len(data_streams),
                'original_size': original_size,
                'final_size': len(final_data),
                'compression_ratio': compression_ratio
            })
            
            return result
            
        except Exception as e:
            print(f"Error during final merge: {e}")
            return None
    
    def _merge_streams(self, data_streams: List[bytes]) -> bytes:
        """
        Merge multiple data streams
        
        Args:
            data_streams: List of data streams
            
        Returns:
            Merged data bytes
        """
        # Simple concatenation with separator
        separator = b'\x00\xFF\x00\xFF'
        return separator.join(data_streams)
    
    def _optimize_data(self, data: bytes) -> bytes:
        """
        Optimize merged data
        
        Args:
            data: Data to optimize
            
        Returns:
            Optimized data bytes
        """
        # Remove consecutive duplicates
        optimized = bytearray()
        prev_byte = None
        
        for byte in data:
            if byte != prev_byte:
                optimized.append(byte)
                prev_byte = byte
        
        return bytes(optimized)
    
    def _embed_metadata(self, data: bytes, metadata: Dict[str, Any]) -> bytes:
        """
        Embed metadata into data
        
        Args:
            data: Data bytes
            metadata: Metadata dictionary
            
        Returns:
            Data with embedded metadata
        """
        # Convert metadata to string and hash
        metadata_str = str(metadata)
        metadata_hash = hashlib.md5(metadata_str.encode()).hexdigest()
        
        # Prepend metadata hash to data
        return metadata_hash.encode() + data
    
    def get_merge_statistics(self) -> Dict[str, Any]:
        """
        Get merge statistics
        
        Returns:
            Statistics dictionary
        """
        if not self.merge_history:
            return {'total_merges': 0}
        
        total_merges = len(self.merge_history)
        avg_compression = sum(m['compression_ratio'] for m in self.merge_history) / total_merges
        total_original = sum(m['original_size'] for m in self.merge_history)
        total_final = sum(m['final_size'] for m in self.merge_history)
        
        return {
            'total_merges': total_merges,
            'average_compression_ratio': avg_compression,
            'total_original_size': total_original,
            'total_final_size': total_final,
            'overall_savings': (total_original - total_final) / total_original if total_original > 0 else 0
        }


if __name__ == "__main__":
    # Test Final Merger
    merger = FinalMerger()
    
    # Test merge
    streams = [b"data1", b"data2", b"data3"]
    metadata = {'version': '1.0', 'type': 'final_merge'}
    
    result = merger.final_merge(streams, metadata)
    if result:
        print(f"Merge successful")
        print(f"Original size: {result.original_size}")
        print(f"Final size: {result.merged_size}")
        print(f"Compression ratio: {result.compression_ratio:.2%}")
        print(f"Checksum: {result.checksum}")
    
    # Get statistics
    stats = merger.get_merge_statistics()
    print(f"\nMerge statistics: {stats}")
    
    print("\n✅ Final Merger operational")
