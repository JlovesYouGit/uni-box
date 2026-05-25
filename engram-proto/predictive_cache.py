#!/usr/bin/env python3
"""
Predictive Cache Population - Automatic cache data from apps
Populates predictive cache from application data
"""

import json
import time
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from threading import Lock
import hashlib


@dataclass
class PredictiveCacheEntry:
    """Represents a predictive cache entry"""
    key: str
    value: Any
    source_app: str
    intent_tags: List[str]
    timestamp: float
    ttl: float
    access_count: int


class PredictiveCache:
    """
    Predictive cache population system
    
    Key Features:
    - Automatic cache population from apps
    - Intent-based caching
    - TTL management
    - Access tracking
    """
    
    def __init__(self, max_size: int = 10000):
        self.cache: Dict[str, PredictiveCacheEntry] = {}
        self.max_size = max_size
        self.lock = Lock()
        self.hit_count = 0
        self.miss_count = 0
        
    def populate_from_app(self, app_name: str, app_data: Dict[str, Any], intent_tags: List[str]) -> None:
        """
        Populate cache from app data
        
        Args:
            app_name: Source application name
            app_data: Application data to cache
            intent_tags: Intent tags for the data
        """
        with self.lock:
            for key, value in app_data.items():
                cache_key = self._generate_cache_key(app_name, key)
                
                entry = PredictiveCacheEntry(
                    key=cache_key,
                    value=value,
                    source_app=app_name,
                    intent_tags=intent_tags,
                    timestamp=time.time(),
                    ttl=3600,  # 1 hour default
                    access_count=0
                )
                
                self.cache[cache_key] = entry
                
                # Evict if over limit
                if len(self.cache) > self.max_size:
                    self._evict_oldest()
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        with self.lock:
            entry = self.cache.get(key)
            if entry:
                # Check TTL
                if time.time() - entry.timestamp < entry.ttl:
                    entry.access_count += 1
                    self.hit_count += 1
                    return entry.value
                else:
                    # Expired
                    del self.cache[key]
                    self.miss_count += 1
                    return None
            else:
                self.miss_count += 1
                return None
    
    def get_by_intent(self, intent: str) -> List[Any]:
        """
        Get all values matching intent
        
        Args:
            intent: Intent tag to match
            
        Returns:
            List of matching values
        """
        with self.lock:
            values = []
            for entry in self.cache.values():
                if intent in entry.intent_tags and time.time() - entry.timestamp < entry.ttl:
                    entry.access_count += 1
                    values.append(entry.value)
            return values
    
    def _generate_cache_key(self, app_name: str, key: str) -> str:
        """
        Generate cache key
        
        Args:
            app_name: Application name
            key: Data key
            
        Returns:
            Cache key string
        """
        return hashlib.md5(f"{app_name}:{key}".encode()).hexdigest()
    
    def _evict_oldest(self) -> None:
        """Evict oldest entry from cache"""
        if not self.cache:
            return
        
        oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k].timestamp)
        del self.cache[oldest_key]
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Statistics dictionary
        """
        with self.lock:
            total_requests = self.hit_count + self.miss_count
            hit_rate = self.hit_count / total_requests if total_requests > 0 else 0
            
            return {
                "cache_size": len(self.cache),
                "max_size": self.max_size,
                "hit_count": self.hit_count,
                "miss_count": self.miss_count,
                "hit_rate": hit_rate
            }
    
    def clear_expired(self) -> None:
        """Clear expired entries"""
        current_time = time.time()
        with self.lock:
            expired_keys = [
                key for key, entry in self.cache.items()
                if current_time - entry.timestamp > entry.ttl
            ]
            for key in expired_keys:
                del self.cache[key]


if __name__ == "__main__":
    # Test Predictive Cache
    cache = PredictiveCache()
    
    print("Predictive Cache Test")
    print("="*50)
    
    # Populate from app
    app_data = {
        "recent_text": "Hello, how are you?",
        "frequent_action": "send_message",
        "context": {"chat": "active"}
    }
    cache.populate_from_app("Messages", app_data, ["chat", "message"])
    
    # Get value
    value = cache.get(cache._generate_cache_key("Messages", "recent_text"))
    print(f"Retrieved: {value}")
    
    # Get by intent
    chat_values = cache.get_by_intent("chat")
    print(f"Chat values: {len(chat_values)}")
    
    # Get stats
    stats = cache.get_stats()
    print(f"Stats: {stats}")
    
    print("\n✅ Predictive Cache operational")
