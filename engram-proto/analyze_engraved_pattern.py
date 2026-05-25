#!/usr/bin/env python3
"""
Analyze Engraved Pattern - Pattern analysis utilities
Analyzes engraved patterns for QR vector optimization
"""

import hashlib
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
import math


@dataclass
class PatternAnalysis:
    """Result of pattern analysis"""
    pattern_type: str
    complexity: float
    symmetry: float
    density: float
    features: List[str]
    recommendations: List[str]


class EngravedPatternAnalyzer:
    """
    Pattern analysis utilities for QR vector optimization
    
    Key Features:
    - Pattern complexity analysis
    - Symmetry detection
    - Density calculation
    - Feature extraction
    - Optimization recommendations
    """
    
    def __init__(self):
        self.analysis_cache: Dict[str, PatternAnalysis] = {}
    
    def analyze_pattern(self, pattern_data: bytes) -> PatternAnalysis:
        """
        Analyze engraved pattern
        
        Args:
            pattern_data: Pattern data bytes
            
        Returns:
            PatternAnalysis result
        """
        cache_key = hashlib.md5(pattern_data).hexdigest()
        
        if cache_key in self.analysis_cache:
            return self.analysis_cache[cache_key]
        
        # Calculate metrics
        complexity = self._calculate_complexity(pattern_data)
        symmetry = self._calculate_symmetry(pattern_data)
        density = self._calculate_density(pattern_data)
        
        # Extract features
        features = self._extract_features(pattern_data)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(complexity, symmetry, density)
        
        # Determine pattern type
        pattern_type = self._determine_pattern_type(features)
        
        analysis = PatternAnalysis(
            pattern_type=pattern_type,
            complexity=complexity,
            symmetry=symmetry,
            density=density,
            features=features,
            recommendations=recommendations
        )
        
        self.analysis_cache[cache_key] = analysis
        return analysis
    
    def _calculate_complexity(self, data: bytes) -> float:
        """
        Calculate pattern complexity
        
        Args:
            data: Pattern data
            
        Returns:
            Complexity score (0.0 to 1.0)
        """
        if not data:
            return 0.0
        
        # Shannon entropy calculation
        byte_counts = [0] * 256
        for byte in data:
            byte_counts[byte] += 1
        
        entropy = 0.0
        for count in byte_counts:
            if count > 0:
                probability = count / len(data)
                entropy -= probability * math.log2(probability)
        
        # Normalize to 0-1 range (max entropy for 8 bits is 8)
        return min(entropy / 8.0, 1.0)
    
    def _calculate_symmetry(self, data: bytes) -> float:
        """
        Calculate pattern symmetry
        
        Args:
            data: Pattern data
            
        Returns:
            Symmetry score (0.0 to 1.0)
        """
        if not data:
            return 0.0
        
        # Check horizontal symmetry
        half = len(data) // 2
        first_half = data[:half]
        second_half = data[-half:]
        
        # Compare reversed halves
        matches = sum(1 for a, b in zip(first_half, second_half[::-1]) if a == b)
        symmetry_score = matches / len(first_half) if first_half else 0.0
        
        return symmetry_score
    
    def _calculate_density(self, data: bytes) -> float:
        """
        Calculate pattern density
        
        Args:
            data: Pattern data
            
        Returns:
            Density score (0.0 to 1.0)
        """
        if not data:
            return 0.0
        
        # Count non-zero bytes
        non_zero = sum(1 for byte in data if byte != 0)
        density = non_zero / len(data)
        
        return density
    
    def _extract_features(self, data: bytes) -> List[str]:
        """
        Extract pattern features
        
        Args:
            data: Pattern data
            
        Returns:
            List of feature names
        """
        features = []
        
        # Check for repeating patterns
        if self._has_repeating_pattern(data):
            features.append("repeating_pattern")
        
        # Check for gradient
        if self._has_gradient(data):
            features.append("gradient")
        
        # Check for noise
        if self._has_noise(data):
            features.append("noise")
        
        # Check for structure
        if self._has_structure(data):
            features.append("structured")
        
        return features
    
    def _has_repeating_pattern(self, data: bytes) -> bool:
        """Check if data has repeating patterns"""
        if len(data) < 4:
            return False
        
        # Check for 2-byte repeats
        for i in range(len(data) - 4):
            if data[i:i+2] == data[i+2:i+4]:
                return True
        return False
    
    def _has_gradient(self, data: bytes) -> bool:
        """Check if data has gradient pattern"""
        if len(data) < 3:
            return False
        
        # Check for monotonic increase/decrease
        increasing = all(data[i] <= data[i+1] for i in range(len(data)-1))
        decreasing = all(data[i] >= data[i+1] for i in range(len(data)-1))
        
        return increasing or decreasing
    
    def _has_noise(self, data: bytes) -> bool:
        """Check if data has noise characteristics"""
        if len(data) < 2:
            return False
        
        # Calculate variance
        mean = sum(data) / len(data)
        variance = sum((x - mean) ** 2 for x in data) / len(data)
        
        # High variance indicates noise
        return variance > 1000
    
    def _has_structure(self, data: bytes) -> bool:
        """Check if data has structured pattern"""
        if len(data) < 4:
            return False
        
        # Check for regular spacing
        differences = [abs(data[i+1] - data[i]) for i in range(len(data)-1)]
        avg_diff = sum(differences) / len(differences)
        
        # Low variance in differences indicates structure
        variance = sum((d - avg_diff) ** 2 for d in differences) / len(differences)
        
        return variance < 100
    
    def _generate_recommendations(self, complexity: float, symmetry: float, density: float) -> List[str]:
        """
        Generate optimization recommendations
        
        Args:
            complexity: Pattern complexity
            symmetry: Pattern symmetry
            density: Pattern density
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        if complexity > 0.8:
            recommendations.append("Consider compression for high complexity")
        
        if symmetry > 0.7:
            recommendations.append("Exploit symmetry for optimization")
        
        if density > 0.9:
            recommendations.append("High density - consider sparse encoding")
        
        if density < 0.3:
            recommendations.append("Low density - consider run-length encoding")
        
        if not recommendations:
            recommendations.append("Pattern is well-balanced")
        
        return recommendations
    
    def _determine_pattern_type(self, features: List[str]) -> str:
        """
        Determine pattern type from features
        
        Args:
            features: Extracted features
            
        Returns:
            Pattern type string
        """
        if "repeating_pattern" in features:
            return "repetitive"
        elif "gradient" in features:
            return "gradient"
        elif "noise" in features:
            return "noisy"
        elif "structured" in features:
            return "structured"
        else:
            return "random"


if __name__ == "__main__":
    # Test Engraved Pattern Analyzer
    analyzer = EngravedPatternAnalyzer()
    
    # Test with different patterns
    test_pattern1 = b"\x00\x01\x02\x03\x04\x05"
    test_pattern2 = b"\xFF\xFF\xFF\xFF\xFF\xFF"
    test_pattern3 = b"\x00\xFF\x00\xFF\x00\xFF"
    
    analysis1 = analyzer.analyze_pattern(test_pattern1)
    print(f"Pattern 1: {analysis1.pattern_type}")
    print(f"Complexity: {analysis1.complexity:.2f}")
    print(f"Symmetry: {analysis1.symmetry:.2f}")
    print(f"Density: {analysis1.density:.2f}")
    
    analysis2 = analyzer.analyze_pattern(test_pattern2)
    print(f"\nPattern 2: {analysis2.pattern_type}")
    print(f"Recommendations: {analysis2.recommendations}")
    
    print("\n✅ Engraved Pattern Analyzer operational")
