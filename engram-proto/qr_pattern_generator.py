#!/usr/bin/env python3
"""
QR Pattern Generator - Pattern generation utilities for QR codes
Generates spiral patterns, Fibonacci sequences, and golden ratio patterns
"""

import math
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class PatternConfig:
    """Configuration for pattern generation"""
    size: int
    golden_ratio: float = 1.618034
    layer_ratio: float = 1.25


class QRPatternGenerator:
    """
    Pattern generation utilities for QR codes
    
    Key Features:
    - Spiral pattern generation
    - Fibonacci-based positioning
    - Golden ratio optimization
    - Multi-dimensional pattern mapping
    """
    
    def __init__(self, config: PatternConfig = None):
        self.config = config or PatternConfig(size=21)
        
    def generate_spiral_pattern(self, size: int = None) -> List[Tuple[int, int]]:
        """
        Generate spiral pattern coordinates
        
        Args:
            size: Size of the grid (default from config)
            
        Returns:
            List of (x, y) coordinates in spiral order
        """
        size = size or self.config.size
        pattern = []
        x, y = 0, 0
        dx, dy = 1, 0
        visited = set()
        
        for _ in range(size * size):
            pattern.append((x, y))
            visited.add((x, y))
            
            # Check if we need to turn
            next_x, next_y = x + dx, y + dy
            if (next_x, next_y) in visited or next_x < 0 or next_x >= size or next_y < 0 or next_y >= size:
                # Turn right
                if dx == 1:
                    dx, dy = 0, 1
                elif dy == 1:
                    dx, dy = -1, 0
                elif dx == -1:
                    dx, dy = 0, -1
                elif dy == -1:
                    dx, dy = 1, 0
            
            x += dx
            y += dy
            
        return pattern
    
    def generate_fibonacci_pattern(self, length: int = 10) -> List[int]:
        """
        Generate Fibonacci sequence pattern
        
        Args:
            length: Length of sequence
            
        Returns:
            List of Fibonacci numbers
        """
        if length <= 0:
            return []
        elif length == 1:
            return [0]
        elif length == 2:
            return [0, 1]
        
        fib = [0, 1]
        for i in range(2, length):
            fib.append(fib[i-1] + fib[i-2])
            
        return fib
    
    def generate_golden_ratio_pattern(self, size: int = None) -> List[float]:
        """
        Generate golden ratio pattern
        
        Args:
            size: Number of pattern elements
            
        Returns:
            List of golden ratio based values
        """
        size = size or self.config.size
        pattern = []
        phi = self.config.golden_ratio
        
        for i in range(size):
            value = (phi ** i) % 1.0
            pattern.append(value)
            
        return pattern
    
    def generate_layer_pattern(self, data_size: int) -> Dict[str, int]:
        """
        Generate layer pattern based on 5:4 ratio
        
        Args:
            data_size: Total data size
            
        Returns:
            Dictionary with layer sizes
        """
        layer_ratio = self.config.layer_ratio
        layer1_size = int(data_size * (layer_ratio / (1 + layer_ratio)))
        layer2_size = data_size - layer1_size
        
        return {
            'layer1': layer1_size,
            'layer2': layer2_size,
            'ratio': layer_ratio
        }
    
    def generate_3d_pattern(self, width: int, height: int, depth: int) -> List[Tuple[int, int, int]]:
        """
        Generate 3D spiral pattern
        
        Args:
            width: Width dimension
            height: Height dimension
            depth: Depth dimension
            
        Returns:
            List of (x, y, z) coordinates in 3D spiral order
        """
        pattern = []
        x, y, z = 0, 0, 0
        dx, dy, dz = 1, 0, 0
        visited = set()
        
        total = width * height * depth
        
        for _ in range(total):
            pattern.append((x, y, z))
            visited.add((x, y, z))
            
            # Check if we need to turn
            next_x, next_y, next_z = x + dx, y + dy, z + dz
            if (next_x, next_y, next_z) in visited or \
               next_x < 0 or next_x >= width or \
               next_y < 0 or next_y >= height or \
               next_z < 0 or next_z >= depth:
                # Turn in 3D
                if dx == 1:
                    dx, dy, dz = 0, 1, 0
                elif dy == 1:
                    dx, dy, dz = 0, 0, 1
                elif dz == 1:
                    dx, dy, dz = -1, 0, 0
                elif dx == -1:
                    dx, dy, dz = 0, -1, 0
                elif dy == -1:
                    dx, dy, dz = 0, 0, -1
                elif dz == -1:
                    dx, dy, dz = 1, 0, 0
            
            x += dx
            y += dy
            z += dz
            
        return pattern
    
    def apply_pattern_to_data(self, data: bytes, pattern: List[int]) -> bytes:
        """
        Apply pattern to data bytes
        
        Args:
            data: Input data bytes
            pattern: Pattern indices
            
        Returns:
            Reordered data bytes
        """
        data_list = list(data)
        pattern_len = len(pattern)
        
        # Extend pattern if needed
        extended_pattern = pattern * ((len(data_list) // pattern_len) + 1)
        extended_pattern = extended_pattern[:len(data_list)]
        
        # Apply pattern
        result = bytearray()
        for i in extended_pattern:
            if i < len(data_list):
                result.append(data_list[i])
                
        return bytes(result)


class PatternAnalyzer:
    """
    Analyzes patterns for optimization
    """
    
    @staticmethod
    def analyze_pattern_efficiency(pattern: List[Any]) -> Dict[str, Any]:
        """
        Analyze pattern efficiency
        
        Args:
            pattern: Pattern to analyze
            
        Returns:
            Analysis results dictionary
        """
        unique_elements = len(set(pattern))
        total_elements = len(pattern)
        efficiency = unique_elements / total_elements if total_elements > 0 else 0
        
        return {
            'unique_elements': unique_elements,
            'total_elements': total_elements,
            'efficiency': efficiency,
            'repetition_rate': 1 - efficiency
        }
    
    @staticmethod
    def find_pattern_cycles(pattern: List[Any]) -> List[int]:
        """
        Find cycles in pattern
        
        Args:
            pattern: Pattern to analyze
            
        Returns:
            List of cycle lengths
        """
        cycles = []
        pattern_len = len(pattern)
        
        for cycle_length in range(1, pattern_len // 2 + 1):
            if pattern_len % cycle_length == 0:
                is_cycle = True
                for i in range(pattern_len):
                    if pattern[i] != pattern[i % cycle_length]:
                        is_cycle = False
                        break
                if is_cycle:
                    cycles.append(cycle_length)
                    
        return cycles


# Example usage
if __name__ == "__main__":
    # Test QR Pattern Generator
    config = PatternConfig(size=10)
    generator = QRPatternGenerator(config)
    
    # Generate patterns
    spiral = generator.generate_spiral_pattern()
    print(f"Spiral pattern (first 10): {spiral[:10]}")
    
    fib = generator.generate_fibonacci_pattern(15)
    print(f"Fibonacci pattern: {fib}")
    
    golden = generator.generate_golden_ratio_pattern(10)
    print(f"Golden ratio pattern: {golden}")
    
    layers = generator.generate_layer_pattern(100)
    print(f"Layer pattern: {layers}")
    
    # Test 3D pattern
    pattern_3d = generator.generate_3d_pattern(3, 3, 3)
    print(f"3D pattern (first 10): {pattern_3d[:10]}")
    
    # Test pattern application
    test_data = b"Hello, World!"
    applied = generator.apply_pattern_to_data(test_data, fib)
    print(f"Applied pattern data: {applied}")
    
    # Test Pattern Analyzer
    analyzer = PatternAnalyzer()
    efficiency = analyzer.analyze_pattern_efficiency(spiral)
    print(f"Spiral efficiency: {efficiency}")
    
    cycles = analyzer.find_pattern_cycles([1, 2, 1, 2, 1, 2])
    print(f"Pattern cycles: {cycles}")
    
    print("\n✅ QR Pattern Generator operational")
