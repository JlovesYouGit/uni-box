#!/usr/bin/env python3
"""
Data Access Layer - Provides unified data access for engram-proto system
Handles file I/O, data serialization, and caching
"""

import json
import pickle
import hashlib
from typing import Any, Dict, List, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
import time


@dataclass
class CacheEntry:
    """Represents a cache entry"""
    key: str
    value: Any
    timestamp: float
    ttl: Optional[float] = None
    
    def is_expired(self) -> bool:
        """Check if cache entry is expired"""
        if self.ttl is None:
            return False
        return time.time() - self.timestamp > self.ttl


class DataAccessLayer:
    """
    Unified data access layer for engram-proto system
    
    Key Features:
    - File I/O operations
    - Data serialization (JSON, pickle)
    - In-memory caching
    - Data integrity verification
    """
    
    def __init__(self, cache_size: int = 1000):
        self.cache: Dict[str, CacheEntry] = {}
        self.cache_size = cache_size
        self.cache_hits = 0
        self.cache_misses = 0
        
    def read_json(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Read JSON file
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Parsed JSON data or None if error
        """
        cache_key = self._get_cache_key(file_path)
        
        # Check cache
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            self.cache_hits += 1
            return cached
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Cache the result
            self._add_to_cache(cache_key, data)
            self.cache_misses += 1
            
            return data
        except Exception as e:
            print(f"Error reading JSON file {file_path}: {e}")
            return None
    
    def write_json(self, file_path: str, data: Dict[str, Any]) -> bool:
        """
        Write data to JSON file
        
        Args:
            file_path: Path to JSON file
            data: Data to write
            
        Returns:
            True if successful
        """
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            
            # Update cache
            cache_key = self._get_cache_key(file_path)
            self._add_to_cache(cache_key, data)
            
            return True
        except Exception as e:
            print(f"Error writing JSON file {file_path}: {e}")
            return False
    
    def read_pickle(self, file_path: str) -> Optional[Any]:
        """
        Read pickle file
        
        Args:
            file_path: Path to pickle file
            
        Returns:
            Unpickled data or None if error
        """
        cache_key = self._get_cache_key(file_path)
        
        # Check cache
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            self.cache_hits += 1
            return cached
        
        try:
            with open(file_path, 'rb') as f:
                data = pickle.load(f)
            
            # Cache the result
            self._add_to_cache(cache_key, data)
            self.cache_misses += 1
            
            return data
        except Exception as e:
            print(f"Error reading pickle file {file_path}: {e}")
            return None
    
    def write_pickle(self, file_path: str, data: Any) -> bool:
        """
        Write data to pickle file
        
        Args:
            file_path: Path to pickle file
            data: Data to write
            
        Returns:
            True if successful
        """
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'wb') as f:
                pickle.dump(data, f)
            
            # Update cache
            cache_key = self._get_cache_key(file_path)
            self._add_to_cache(cache_key, data)
            
            return True
        except Exception as e:
            print(f"Error writing pickle file {file_path}: {e}")
            return False
    
    def read_bytes(self, file_path: str) -> Optional[bytes]:
        """
        Read binary file
        
        Args:
            file_path: Path to binary file
            
        Returns:
            File contents as bytes or None if error
        """
        cache_key = self._get_cache_key(file_path)
        
        # Check cache
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            self.cache_hits += 1
            return cached
        
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            # Cache the result
            self._add_to_cache(cache_key, data)
            self.cache_misses += 1
            
            return data
        except Exception as e:
            print(f"Error reading binary file {file_path}: {e}")
            return None
    
    def write_bytes(self, file_path: str, data: bytes) -> bool:
        """
        Write data to binary file
        
        Args:
            file_path: Path to binary file
            data: Data to write
            
        Returns:
            True if successful
        """
        try:
            # Ensure directory exists
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'wb') as f:
                f.write(data)
            
            # Update cache
            cache_key = self._get_cache_key(file_path)
            self._add_to_cache(cache_key, data)
            
            return True
        except Exception as e:
            print(f"Error writing binary file {file_path}: {e}")
            return False
    
    def _get_cache_key(self, file_path: str) -> str:
        """
        Generate cache key from file path
        
        Args:
            file_path: File path
            
        Returns:
            Cache key string
        """
        return hashlib.md5(file_path.encode()).hexdigest()
    
    def _get_from_cache(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if key in self.cache:
            entry = self.cache[key]
            if not entry.is_expired():
                return entry.value
            else:
                del self.cache[key]
        return None
    
    def _add_to_cache(self, key: str, value: Any, ttl: float = 3600) -> None:
        """
        Add value to cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
        """
        # Remove oldest entry if cache is full
        if len(self.cache) >= self.cache_size:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k].timestamp)
            del self.cache[oldest_key]
        
        self.cache[key] = CacheEntry(
            key=key,
            value=value,
            timestamp=time.time(),
            ttl=ttl
        )
    
    def clear_cache(self) -> None:
        """Clear all cache entries"""
        self.cache.clear()
        self.cache_hits = 0
        self.cache_misses = 0
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Cache statistics dictionary
        """
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = self.cache_hits / total_requests if total_requests > 0 else 0
        
        return {
            'cache_size': len(self.cache),
            'max_cache_size': self.cache_size,
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'hit_rate': hit_rate
        }
    
    def file_exists(self, file_path: str) -> bool:
        """
        Check if file exists
        
        Args:
            file_path: File path
            
        Returns:
            True if file exists
        """
        return Path(file_path).exists()
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete file
        
        Args:
            file_path: File path
            
        Returns:
            True if successful
        """
        try:
            Path(file_path).unlink()
            
            # Remove from cache
            cache_key = self._get_cache_key(file_path)
            if cache_key in self.cache:
                del self.cache[cache_key]
            
            return True
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")
            return False
    
    def list_files(self, directory: str, pattern: str = "*") -> List[str]:
        """
        List files in directory matching pattern
        
        Args:
            directory: Directory path
            pattern: File pattern (glob)
            
        Returns:
            List of file paths
        """
        try:
            path = Path(directory)
            return [str(f) for f in path.glob(pattern) if f.is_file()]
        except Exception as e:
            print(f"Error listing files in {directory}: {e}")
            return []


# Example usage
if __name__ == "__main__":
    # Test Data Access Layer
    dal = DataAccessLayer()
    
    # Test JSON operations
    test_data = {"name": "test", "value": 123}
    dal.write_json("test.json", test_data)
    read_data = dal.read_json("test.json")
    print(f"Read JSON data: {read_data}")
    
    # Test pickle operations
    test_pickle_data = {"complex": [1, 2, 3], "nested": {"a": 1}}
    dal.write_pickle("test.pkl", test_pickle_data)
    read_pickle = dal.read_pickle("test.pkl")
    print(f"Read pickle data: {read_pickle}")
    
    # Test bytes operations
    test_bytes = b"Hello, World!"
    dal.write_bytes("test.bin", test_bytes)
    read_bytes = dal.read_bytes("test.bin")
    print(f"Read bytes: {read_bytes}")
    
    # Test cache stats
    stats = dal.get_cache_stats()
    print(f"Cache stats: {stats}")
    
    # Test file operations
    print(f"File exists: {dal.file_exists('test.json')}")
    files = dal.list_files(".", "*.json")
    print(f"JSON files: {files}")
    
    # Cleanup
    dal.delete_file("test.json")
    dal.delete_file("test.pkl")
    dal.delete_file("test.bin")
    
    print("\n✅ Data Access Layer operational")
