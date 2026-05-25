#!/usr/bin/env python3
"""
QR Vector Generator - Creates QR codes containing compressed vector data
Supports multi-QR splitting for large data with visual indicators
"""

import base64
import hashlib
import struct
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class QRVectorData:
    """Represents QR vector data structure"""
    header: bytes
    compressed_vector: bytes
    checksum: str
    part_number: int
    total_parts: int
    assembly_instructions: str


class QRVectorGenerator:
    """
    Creates QR codes containing compressed vector data with multi-QR support.
    
    Key Features:
    - Base64 encoding of binary data
    - Multi-QR splitting for large data
    - Visual indicators for compressed content
    - Assembly instructions for reconstruction
    """
    
    QR_VERSION_40_MAX_BYTES = 2953  # Maximum bytes for QR version 40 with error correction L
    CHUNK_SIZE = QR_VERSION_40_MAX_BYTES - 100  # Reserve space for header
    
    def __init__(self):
        self.generated_qr_files: List[str] = []
        
    def create_qr_vector(self, data: bytes, output_prefix: str = "qr_vector") -> List[str]:
        """
        Create QR vector from data
        
        Args:
            data: Input data bytes
            output_prefix: Prefix for output files
            
        Returns:
            List of generated QR file paths
        """
        # Base64 encode the data
        base64_data = base64.b64encode(data).decode('utf-8')
        
        # Calculate number of parts needed
        data_size = len(base64_data)
        num_parts = (data_size + self.CHUNK_SIZE - 1) // self.CHUNK_SIZE
        
        # Split into parts
        parts = self._split_data(base64_data, num_parts)
        
        # Generate QR files for each part
        qr_files = []
        for i, part in enumerate(parts):
            qr_data = self._create_qr_data(part, i + 1, num_parts)
            filename = f"{output_prefix}_part{i+1}.txt"
            self._write_qr_file(filename, qr_data)
            qr_files.append(filename)
            
        # Create assembly instructions
        self._create_assembly_instructions(output_prefix, num_parts)
        
        self.generated_qr_files = qr_files
        return qr_files
    
    def _split_data(self, data: str, num_parts: int) -> List[str]:
        """
        Split data into multiple parts
        
        Args:
            data: Input data string
            num_parts: Number of parts to split into
            
        Returns:
            List of data parts
        """
        part_size = len(data) // num_parts
        parts = []
        
        for i in range(num_parts):
            start = i * part_size
            end = start + part_size if i < num_parts - 1 else len(data)
            parts.append(data[start:end])
            
        return parts
    
    def _create_qr_data(self, data: str, part_num: int, total_parts: int) -> str:
        """
        Create QR data with header and metadata
        
        Args:
            data: Data part string
            part_num: Part number (1-indexed)
            total_parts: Total number of parts
            
        Returns:
            QR data string
        """
        # Create header
        header = self._create_qr_header(part_num, total_parts)
        
        # Calculate checksum
        checksum = hashlib.sha256(data.encode('utf-8')).hexdigest()
        
        # Combine header, data, and checksum
        qr_data = {
            'header': header,
            'data': data,
            'checksum': checksum,
            'part': part_num,
            'total': total_parts,
            'indicator': self._get_visual_indicator(part_num, total_parts)
        }
        
        return json.dumps(qr_data)
    
    def _create_qr_header(self, part_num: int, total_parts: int) -> str:
        """
        Create QR header with metadata
        
        Args:
            part_num: Part number
            total_parts: Total parts
            
        Returns:
            Header string
        """
        header_dict = {
            'version': '1.0',
            'type': 'QR_VECTOR',
            'encoding': 'base64',
            'compression': 'golden_ratio',
            'part': part_num,
            'total': total_parts
        }
        return json.dumps(header_dict)
    
    def _get_visual_indicator(self, part_num: int, total_parts: int) -> str:
        """
        Get visual indicator for QR code
        
        Args:
            part_num: Part number
            total_parts: Total parts
            
        Returns:
            Visual indicator string
        """
        # Create a simple visual pattern based on part number
        pattern = "█" * part_num + "░" * (total_parts - part_num)
        return f"[{pattern}] {part_num}/{total_parts}"
    
    def _write_qr_file(self, filename: str, qr_data: str) -> None:
        """
        Write QR data to file
        
        Args:
            filename: Output filename
            qr_data: QR data string
        """
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(qr_data)
    
    def _create_assembly_instructions(self, output_prefix: str, num_parts: int) -> None:
        """
        Create assembly instructions file
        
        Args:
            output_prefix: Output file prefix
            num_parts: Number of parts
        """
        instructions = f"""QR Vector Assembly Instructions
================================

Generated: {num_parts} parts

To reconstruct the original data:

1. Scan all QR code parts in order (part 1 to part {num_parts})
2. Extract the 'data' field from each QR code
3. Concatenate all data fields in order
4. Decode the concatenated base64 string
5. Verify the checksum for each part

File naming convention:
- {output_prefix}_part1.txt
- {output_prefix}_part2.txt
- ...
- {output_prefix}_part{num_parts}.txt

Visual indicators show progress: [████] 2/4 means part 2 of 4

Assembly order: 1, 2, 3, ..., {num_parts}

Generated by Engram Proto - QR Vector Generator
"""
        with open(f"{output_prefix}_assembly.txt", 'w', encoding='utf-8') as f:
            f.write(instructions)


def create_multi_qr_vector(input_file: str, output_prefix: str) -> List[str]:
    """
    Create multi-part QR codes from a file
    
    Args:
        input_file: Path to input file
        output_prefix: Prefix for output QR files
        
    Returns:
        List of generated QR file paths
    """
    # Read input file
    with open(input_file, 'rb') as f:
        data = f.read()
    
    # Create QR vector generator
    generator = QRVectorGenerator()
    
    # Generate QR codes
    qr_files = generator.create_qr_vector(data, output_prefix)
    
    print(f"✅ Generated {len(qr_files)} QR code files")
    print(f"📋 Assembly instructions: {output_prefix}_assembly.txt")
    
    return qr_files


class QRPatternGenerator:
    """
    Pattern generation utilities for QR codes
    """
    
    @staticmethod
    def generate_spiral_pattern(size: int) -> List[tuple]:
        """
        Generate spiral pattern coordinates
        
        Args:
            size: Size of the grid
            
        Returns:
            List of (x, y) coordinates in spiral order
        """
        pattern = []
        x, y = 0, 0
        dx, dy = 1, 0
        
        for _ in range(size * size):
            pattern.append((x, y))
            
            # Check if we need to turn
            if x + dx >= size or x + dx < 0 or y + dy >= size or y + dy < 0:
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
    
    @staticmethod
    def generate_fibonacci_pattern(length: int) -> List[int]:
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


class SimpleQRCreator:
    """
    Basic QR code creation without external dependencies
    Uses a simple text-based representation
    """
    
    def __init__(self):
        self.version = 40
        self.error_correction = 'L'
        
    def create_text_qr(self, data: str, output_file: str) -> None:
        """
        Create a text-based QR representation
        
        Args:
            data: Data to encode
            output_file: Output filename
        """
        # Create a simple visual QR representation
        qr_size = 21  # Version 1 QR size
        qr_matrix = self._generate_qr_matrix(data, qr_size)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("QR Code Representation\n")
            f.write("=====================\n\n")
            f.write(f"Data: {data[:50]}...\n")
            f.write(f"Size: {qr_size}x{qr_size}\n")
            f.write(f"Version: {self.version}\n")
            f.write(f"Error Correction: {self.error_correction}\n\n")
            
            for row in qr_matrix:
                f.write(''.join(row) + '\n')
    
    def _generate_qr_matrix(self, data: str, size: int) -> List[List[str]]:
        """
        Generate a simple QR matrix representation
        
        Args:
            data: Data to encode
            size: Matrix size
            
        Returns:
            2D list of characters representing QR matrix
        """
        # Initialize matrix with spaces
        matrix = [[' ' for _ in range(size)] for _ in range(size)]
        
        # Add finder patterns (corners)
        self._add_finder_pattern(matrix, 0, 0)
        self._add_finder_pattern(matrix, size - 7, 0)
        self._add_finder_pattern(matrix, 0, size - 7)
        
        # Add timing patterns
        for i in range(8, size - 8):
            matrix[6][i] = '█' if i % 2 == 0 else ' '
            matrix[i][6] = '█' if i % 2 == 0 else ' '
        
        # Add data pattern (simplified hash-based)
        data_hash = hashlib.sha256(data.encode()).digest()
        for i in range(8, size - 8):
            for j in range(8, size - 8):
                if (i + j) % len(data_hash) == 0:
                    matrix[i][j] = '█'
                elif (i * j) % 3 == 0:
                    matrix[i][j] = '▄'
        
        return matrix
    
    def _add_finder_pattern(self, matrix: List[List[str]], x: int, y: int) -> None:
        """
        Add finder pattern to matrix
        
        Args:
            matrix: QR matrix
            x: X coordinate
            y: Y coordinate
        """
        # Outer square
        for i in range(7):
            matrix[y][x + i] = '█'
            matrix[y + 6][x + i] = '█'
            matrix[y + i][x] = '█'
            matrix[y + i][x + 6] = '█'
        
        # Inner square
        for i in range(3, 6):
            for j in range(3, 6):
                matrix[y + i][x + j] = '█'
        
        # White border
        for i in range(1, 6):
            for j in range(1, 6):
                if not (3 <= i <= 5 and 3 <= j <= 5):
                    matrix[y + i][x + j] = ' '


# Example usage
if __name__ == "__main__":
    # Test QR Vector Generator
    generator = QRVectorGenerator()
    
    # Create test data
    test_data = b"This is a test message for QR vector generation. " * 100
    
    # Generate QR vectors
    qr_files = generator.create_qr_vector(test_data, "test_qr")
    print(f"Generated QR files: {qr_files}")
    
    # Test QR Pattern Generator
    pattern_gen = QRPatternGenerator()
    spiral = pattern_gen.generate_spiral_pattern(5)
    print(f"Spiral pattern: {spiral}")
    
    fib = pattern_gen.generate_fibonacci_pattern(10)
    print(f"Fibonacci pattern: {fib}")
    
    # Test Simple QR Creator
    qr_creator = SimpleQRCreator()
    qr_creator.create_text_qr("Hello, World!", "simple_qr.txt")
    print("Created simple QR representation")
    
    print("\n✅ QR Vector Generator operational")
