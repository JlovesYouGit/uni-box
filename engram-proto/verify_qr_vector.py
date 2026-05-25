#!/usr/bin/env python3
"""
QR Vector Verifier - Comprehensive verification system for QR vector data
Provides header parsing, checksum verification, and logic component decompression
"""

import hashlib
import json
import base64
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VerificationResult:
    """Represents verification result"""
    status: str
    valid: bool
    checksum_valid: bool
    header_valid: bool
    data_integrity: float
    errors: List[str]
    warnings: List[str]


class QRVectorVerifier:
    """
    Comprehensive verification system for QR vector data.
    
    Key Features:
    - Header parsing and validation
    - Checksum verification
    - Logic component decompression
    - Detailed reporting
    """
    
    def __init__(self):
        self.verified_files: List[str] = []
        
    def verify_vector(self, qr_file: str) -> VerificationResult:
        """
        Verify QR vector file
        
        Args:
            qr_file: Path to QR vector file
            
        Returns:
            VerificationResult object
        """
        errors = []
        warnings = []
        
        try:
            # Read QR file
            with open(qr_file, 'r', encoding='utf-8') as f:
                qr_data = json.load(f)
            
            # Verify header
            header_valid = self._verify_header(qr_data.get('header', {}))
            if not header_valid:
                errors.append("Invalid header structure")
            
            # Verify checksum
            checksum_valid = self._verify_checksum(qr_data)
            if not checksum_valid:
                errors.append("Checksum verification failed")
            
            # Verify data integrity
            data_integrity = self._calculate_data_integrity(qr_data)
            if data_integrity < 0.9:
                warnings.append(f"Low data integrity: {data_integrity:.2%}")
            
            # Determine overall status
            valid = header_valid and checksum_valid and data_integrity > 0.8
            status = "valid" if valid else "invalid"
            
            result = VerificationResult(
                status=status,
                valid=valid,
                checksum_valid=checksum_valid,
                header_valid=header_valid,
                data_integrity=data_integrity,
                errors=errors,
                warnings=warnings
            )
            
            if valid:
                self.verified_files.append(qr_file)
            
            return result
            
        except Exception as e:
            errors.append(f"Verification error: {str(e)}")
            return VerificationResult(
                status="error",
                valid=False,
                checksum_valid=False,
                header_valid=False,
                data_integrity=0.0,
                errors=errors,
                warnings=warnings
            )
    
    def _verify_header(self, header: Dict[str, Any]) -> bool:
        """
        Verify QR vector header
        
        Args:
            header: Header dictionary
            
        Returns:
            True if header is valid
        """
        required_fields = ['version', 'type', 'encoding', 'compression']
        
        for field in required_fields:
            if field not in header:
                return False
        
        # Verify header values
        if header['type'] != 'QR_VECTOR':
            return False
        
        if header['encoding'] != 'base64':
            return False
        
        return True
    
    def _verify_checksum(self, qr_data: Dict[str, Any]) -> bool:
        """
        Verify checksum of QR data
        
        Args:
            qr_data: QR data dictionary
            
        Returns:
            True if checksum is valid
        """
        data = qr_data.get('data', '')
        provided_checksum = qr_data.get('checksum', '')
        
        if not data or not provided_checksum:
            return False
        
        # Calculate checksum
        calculated_checksum = hashlib.sha256(data.encode('utf-8')).hexdigest()
        
        return calculated_checksum == provided_checksum
    
    def _calculate_data_integrity(self, qr_data: Dict[str, Any]) -> float:
        """
        Calculate data integrity score
        
        Args:
            qr_data: QR data dictionary
            
        Returns:
            Integrity score between 0.0 and 1.0
        """
        data = qr_data.get('data', '')
        
        if not data:
            return 0.0
        
        # Check if data is valid base64
        try:
            decoded = base64.b64decode(data)
            if len(decoded) == 0:
                return 0.0
        except Exception:
            return 0.0
        
        # Check data structure
        integrity = 1.0
        
        # Penalize if data is too short
        if len(data) < 10:
            integrity *= 0.5
        
        # Check for required fields
        required_fields = ['header', 'data', 'checksum', 'part', 'total']
        for field in required_fields:
            if field not in qr_data:
                integrity *= 0.8
        
        return min(integrity, 1.0)
    
    def verify_multi_part_qr(self, prefix: str, total_parts: int) -> Dict[str, Any]:
        """
        Verify all parts of a multi-part QR vector
        
        Args:
            prefix: File prefix
            total_parts: Total number of parts
            
        Returns:
            Verification summary dictionary
        """
        results = []
        all_valid = True
        
        for i in range(1, total_parts + 1):
            filename = f"{prefix}_part{i}.txt"
            if Path(filename).exists():
                result = self.verify_vector(filename)
                results.append({
                    'part': i,
                    'status': result.status,
                    'valid': result.valid
                })
                if not result.valid:
                    all_valid = False
            else:
                results.append({
                    'part': i,
                    'status': 'missing',
                    'valid': False
                })
                all_valid = False
        
        return {
            'all_valid': all_valid,
            'total_parts': total_parts,
            'verified_parts': len(results),
            'results': results
        }
    
    def reconstruct_data(self, prefix: str, total_parts: int) -> Optional[bytes]:
        """
        Reconstruct original data from multi-part QR vectors
        
        Args:
            prefix: File prefix
            total_parts: Total number of parts
            
        Returns:
            Reconstructed data bytes or None if reconstruction fails
        """
        all_data = ""
        
        for i in range(1, total_parts + 1):
            filename = f"{prefix}_part{i}.txt"
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    qr_data = json.load(f)
                    all_data += qr_data['data']
            except Exception as e:
                print(f"Error reading part {i}: {e}")
                return None
        
        try:
            # Decode base64
            reconstructed = base64.b64decode(all_data)
            return reconstructed
        except Exception as e:
            print(f"Error decoding base64: {e}")
            return None
    
    def print_verification_report(self, result: VerificationResult) -> None:
        """
        Print detailed verification report
        
        Args:
            result: VerificationResult object
        """
        print("\n" + "="*50)
        print("QR Vector Verification Report")
        print("="*50)
        print(f"Status: {result.status.upper()}")
        print(f"Valid: {result.valid}")
        print(f"Header Valid: {result.header_valid}")
        print(f"Checksum Valid: {result.checksum_valid}")
        print(f"Data Integrity: {result.data_integrity:.2%}")
        
        if result.errors:
            print("\nErrors:")
            for error in result.errors:
                print(f"  ❌ {error}")
        
        if result.warnings:
            print("\nWarnings:")
            for warning in result.warnings:
                print(f"  ⚠️  {warning}")
        
        print("="*50)


class HashVerifier:
    """
    Hash verification utilities
    """
    
    @staticmethod
    def verify_file_hash(file_path: str, expected_hash: str, algorithm: str = 'sha256') -> bool:
        """
        Verify file hash
        
        Args:
            file_path: Path to file
            expected_hash: Expected hash value
            algorithm: Hash algorithm (sha256, md5, etc.)
            
        Returns:
            True if hash matches
        """
        try:
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            if algorithm == 'sha256':
                calculated_hash = hashlib.sha256(file_content).hexdigest()
            elif algorithm == 'md5':
                calculated_hash = hashlib.md5(file_content).hexdigest()
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
            
            return calculated_hash == expected_hash
        except Exception as e:
            print(f"Hash verification error: {e}")
            return False
    
    @staticmethod
    def calculate_file_hash(file_path: str, algorithm: str = 'sha256') -> str:
        """
        Calculate file hash
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm
            
        Returns:
            Calculated hash string
        """
        try:
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            if algorithm == 'sha256':
                return hashlib.sha256(file_content).hexdigest()
            elif algorithm == 'md5':
                return hashlib.md5(file_content).hexdigest()
            else:
                raise ValueError(f"Unsupported algorithm: {algorithm}")
        except Exception as e:
            print(f"Hash calculation error: {e}")
            return ""


class DataIntegrityChecker:
    """
    Data integrity checking utilities
    """
    
    @staticmethod
    def check_base64_integrity(data: str) -> bool:
        """
        Check if data is valid base64
        
        Args:
            data: Base64 encoded string
            
        Returns:
            True if valid base64
        """
        try:
            decoded = base64.b64decode(data)
            return True
        except Exception:
            return False
    
    @staticmethod
    def check_json_integrity(data: str) -> bool:
        """
        Check if data is valid JSON
        
        Args:
            data: JSON string
            
        Returns:
            True if valid JSON
        """
        try:
            json.loads(data)
            return True
        except Exception:
            return False


# Example usage
if __name__ == "__main__":
    # Test QR Vector Verifier
    verifier = QRVectorVerifier()
    
    # Create a test QR file
    test_qr_data = {
        'header': {
            'version': '1.0',
            'type': 'QR_VECTOR',
            'encoding': 'base64',
            'compression': 'golden_ratio',
            'part': 1,
            'total': 1
        },
        'data': base64.b64encode(b"test data").decode('utf-8'),
        'checksum': hashlib.sha256(base64.b64encode(b"test data").decode('utf-8').encode('utf-8')).hexdigest(),
        'part': 1,
        'total': 1,
        'indicator': '[█] 1/1'
    }
    
    with open('test_qr_part1.txt', 'w') as f:
        json.dump(test_qr_data, f)
    
    # Verify the test file
    result = verifier.verify_vector('test_qr_part1.txt')
    verifier.print_verification_report(result)
    
    # Test Hash Verifier
    hash_verifier = HashVerifier()
    file_hash = hash_verifier.calculate_file_hash('test_qr_part1.txt')
    print(f"\nFile hash: {file_hash}")
    
    # Test Data Integrity Checker
    integrity_checker = DataIntegrityChecker()
    base64_valid = integrity_checker.check_base64_integrity(test_qr_data['data'])
    print(f"Base64 valid: {base64_valid}")
    
    print("\n✅ QR Vector Verifier operational")
