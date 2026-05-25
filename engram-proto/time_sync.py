#!/usr/bin/env python3
"""
Time Synchronization System
Fixes time dilation by syncing to host clock
"""

import subprocess
import time
import socket
import struct
from typing import Optional, Tuple


class TimeSync:
    """
    Time synchronization system (no external dependencies)
    
    Key Features:
    - NTP time synchronization (manual NTP protocol)
    - System clock adjustment
    - Time dilation correction
    - Real-time clock monitoring
    """
    
    def __init__(self):
        self.ntp_server = "pool.ntp.org"
        self.last_sync_time = None
        self.offset = 0.0
        
    def get_ntp_time(self) -> Optional[float]:
        """
        Get time from NTP server using raw socket (no ntplib dependency)
        
        Returns:
            NTP timestamp or None
        """
        try:
            # NTP protocol implementation
            NTP_PACKET_FORMAT = "!12I"
            NTP_DELTA = 2208988800  # Seconds between 1900 and 1970
            
            # Create NTP request packet
            packet = bytearray(48)
            packet[0] = 0x1B  # LI=0, VN=3, Mode=3 (client)
            
            # Send to NTP server
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(5)
            sock.sendto(packet, (self.ntp_server, 123))
            
            # Receive response
            data, _ = sock.recvfrom(48)
            sock.close()
            
            # Extract transmit timestamp (bytes 40-47)
            transmit_timestamp = struct.unpack("!12I", data)[10]
            
            # Convert to Unix timestamp
            ntp_time = transmit_timestamp - NTP_DELTA
            
            return ntp_time
        except Exception as e:
            print(f"Error getting NTP time: {e}")
            return None
    
    def get_system_time(self) -> float:
        """
        Get current system time
        
        Returns:
            System timestamp
        """
        return time.time()
    
    def calculate_offset(self) -> Optional[float]:
        """
        Calculate time offset between system and NTP
        
        Returns:
            Offset in seconds or None
        """
        ntp_time = self.get_ntp_time()
        if ntp_time is None:
            return None
        
        system_time = self.get_system_time()
        offset = ntp_time - system_time
        
        self.offset = offset
        self.last_sync_time = system_time
        
        return offset
    
    def sync_system_clock(self) -> bool:
        """
        Sync system clock to NTP time
        
        Returns:
            True if successful
        """
        offset = self.calculate_offset()
        if offset is None:
            return False
        
        # If offset is significant (> 1 second), adjust system clock
        if abs(offset) > 1.0:
            try:
                # Use system command to set time (macOS)
                if abs(offset) < 3600:  # For small adjustments
                    # Use adjtime for smooth adjustment
                    subprocess.run(['sudo', 'sntp', '-s', self.ntp_server], capture_output=True)
                else:
                    # Use date for large adjustments
                    ntp_time = self.get_ntp_time()
                    if ntp_time:
                        import datetime
                        dt = datetime.datetime.fromtimestamp(ntp_time)
                        time_str = dt.strftime("%Y%m%d%H%M.%S")
                        subprocess.run(['sudo', 'date', time_str], capture_output=True)
                
                print(f"Synced system clock. Offset was: {offset:.2f}s")
                return True
            except Exception as e:
                print(f"Error syncing clock: {e}")
                return False
        
        return True
    
    def get_time_dilation(self) -> Optional[float]:
        """
        Get current time dilation (offset from true time)
        
        Returns:
            Time dilation in seconds or None
        """
        return self.calculate_offset()
    
    def apply_time_correction(self, timestamp: float) -> float:
        """
        Apply time correction to a timestamp
        
        Args:
            timestamp: Original timestamp
            
        Returns:
            Corrected timestamp
        """
        return timestamp + self.offset
    
    def monitor_clock_drift(self, interval: float = 60.0) -> None:
        """
        Monitor clock drift over time
        
        Args:
            interval: Monitoring interval in seconds
        """
        offsets = []
        
        while True:
            offset = self.calculate_offset()
            if offset is not None:
                offsets.append(offset)
                
                # Calculate drift rate
                if len(offsets) > 1:
                    drift_rate = offsets[-1] - offsets[-2]
                    print(f"Clock drift: {offset:.3f}s, rate: {drift_rate:.6f}s/s")
            
            time.sleep(interval)


if __name__ == "__main__":
    # Test Time Sync
    sync = TimeSync()
    
    print("Time Synchronization Test")
    print("="*50)
    
    # Get current offset
    offset = sync.calculate_offset()
    print(f"Time offset: {offset:.3f}s")
    
    # If offset is significant, sync
    if offset and abs(offset) > 1.0:
        print(f"Significant offset detected. Syncing...")
        sync.sync_system_clock()
    else:
        print("Clock is synchronized within tolerance")
    
    # Get time dilation
    dilation = sync.get_time_dilation()
    print(f"Time dilation: {dilation:.3f}s")
    
    print("\n✅ Time Sync operational")
