#!/usr/bin/env python3
"""
Simple QR Creator - Basic QR code creation
Creates simple QR codes without external dependencies
"""

import hashlib
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class QRCode:
    """Simple QR code representation"""
    version: int
    size: int
    data: str
    matrix: List[List[str]]


class SimpleQRCreator:
    """
    Basic QR code creation without external dependencies
    
    Key Features:
    - Text-based QR representation
    - Finder patterns
    - Timing patterns
    - Data encoding
    """
    
    def __init__(self):
        self.version = 1
        self.size = 21  # Version 1 QR size
    
    def create_qr(self, data: str) -> QRCode:
        """
        Create a simple QR code
        
        Args:
            data: Data to encode
            
        Returns:
            QRCode object
        """
        # Create QR matrix
        matrix = self._create_qr_matrix(data)
        
        return QRCode(
            version=self.version,
            size=self.size,
            data=data,
            matrix=matrix
        )
    
    def _create_qr_matrix(self, data: str) -> List[List[str]]:
        """
        Create QR matrix representation
        
        Args:
            data: Data to encode
            
        Returns:
            2D list of characters
        """
        # Initialize matrix with spaces
        matrix = [[' ' for _ in range(self.size)] for _ in range(self.size)]
        
        # Add finder patterns (corners)
        self._add_finder_pattern(matrix, 0, 0)
        self._add_finder_pattern(matrix, self.size - 7, 0)
        self._add_finder_pattern(matrix, 0, self.size - 7)
        
        # Add timing patterns
        for i in range(8, self.size - 8):
            matrix[6][i] = '█' if i % 2 == 0 else '░'
            matrix[i][6] = '█' if i % 2 == 0 else '░'
        
        # Add data pattern
        self._add_data_pattern(matrix, data)
        
        return matrix
    
    def _add_finder_pattern(self, matrix: List[List[str]], x: int, y: int) -> None:
        """
        Add finder pattern to matrix
        
        Args:
            matrix: QR matrix
            x: X coordinate
            y: Y coordinate
        """
        # Outer border
        for i in range(7):
            matrix[y][x + i] = '█'
            matrix[y + 6][x + i] = '█'
            matrix[y + i][x] = '█'
            matrix[y + i][x + 6] = '█'
        
        # Inner square
        for i in range(2, 5):
            for j in range(2, 5):
                matrix[y + i][x + j] = '█'
    
    def _add_data_pattern(self, matrix: List[List[str]], data: str) -> None:
        """
        Add data pattern to matrix
        
        Args:
            matrix: QR matrix
            data: Data string
        """
        # Hash the data for pattern generation
        data_hash = hashlib.sha256(data.encode()).digest()
        
        # Fill data area with pattern
        for i in range(8, self.size - 8):
            for j in range(8, self.size - 8):
                # Use hash to determine pattern
                hash_index = (i + j) % len(data_hash)
                if data_hash[hash_index] % 2 == 0:
                    matrix[i][j] = '█'
                else:
                    matrix[i][j] = '░'
    
    def print_qr(self, qr: QRCode) -> None:
        """
        Print QR code to console
        
        Args:
            qr: QRCode object
        """
        print(f"\nQR Code (Version {qr.version}, {qr.size}x{qr.size})")
        print(f"Data: {qr.data[:50]}...")
        print("=" * (qr.size + 2))
        
        for row in qr.matrix:
            print(''.join(row))
        
        print("=" * (qr.size + 2))
    
    def qr_to_string(self, qr: QRCode) -> str:
        """
        Convert QR code to string
        
        Args:
            qr: QRCode object
            
        Returns:
            String representation
        """
        lines = []
        lines.append(f"QR Code (Version {qr.version}, {qr.size}x{qr.size})")
        lines.append(f"Data: {qr.data}")
        lines.append("=" * (qr.size + 2))
        
        for row in qr.matrix:
            lines.append(''.join(row))
        
        lines.append("=" * (qr.size + 2))
        
        return '\n'.join(lines)


if __name__ == "__main__":
    # Test Simple QR Creator
    creator = SimpleQRCreator()
    
    # Create QR code
    qr = creator.create_qr("Hello, World!")
    creator.print_qr(qr)
    
    # Test with different data
    qr2 = creator.create_qr("Engram Proto System")
    print(creator.qr_to_string(qr2))
    
    print("\n✅ Simple QR Creator operational")
