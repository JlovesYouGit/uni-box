#!/usr/bin/env python3
"""
Main Entry Point - Auto-executes engram-proto system
This script runs automatically when the system starts
"""

import sys
import os
import time
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from auto_executor import AutoExecutor
from device_mesh import DeviceMesh
from os_layer_interface import OSLayerInterface
from input_field_capture import InputFieldCapture
from app_state_scanner import AppStateScanner
from predictive_cache import PredictiveCache
from on_device_ml import SimpleMLP, MLPConfig
from text_image_prediction import TextImagePredictor
from embedding_generator import EmbeddingGenerator
from intent_detection import IntentDetector
from intent_graph import IntentGraph
from smart_routing import SmartRouter
from hash_ledger import HashLedger
from equilibrium import EquilibriumCalculator
from proximity_routing import ProximityRouter
from shadow_automation import ShadowAutomation
from input_simulation import InputSimulator
from no_code_agents import NoCodeAgentSystem
from consciousness_replication import ConsciousnessReplicator
from decision_tracking import DecisionTracker
from persona_management import PersonaManager
from device_fingerprint import DeviceFingerprint
from wormhole_channel import WormholeChannel
from server_tracking import ServerTracker
from hardware_monitor import HardwareMonitor
from policy_engine import PolicyEngine
from user_identity import UserIdentitySystem
from interactive_protocol import InteractiveProtocol


def main():
    """Main entry point - auto-executes all components"""
    print("Engram Proto System - Auto-Starting...")
    print("="*60)
    
    # Initialize OS layer interface
    print("Initializing OS layer interface...")
    os_interface = OSLayerInterface()
    os_interface.detect_drivers()
    os_interface.request_permissions()
    print(f"OS: {os_interface.system_info.os_name}")
    print(f"Ready: {os_interface.get_status()['ready']}")
    
    # Start device mesh
    print("\nStarting device mesh...")
    mesh = DeviceMesh()
    if mesh.start_mesh():
        print(f"Mesh started on port {mesh.port}")
        print(f"Device ID: {mesh.device_id}")
    else:
        print("Failed to start mesh")
    
    # Auto-execute all components
    print("\nAuto-executing components...")
    executor = AutoExecutor()
    
    # Run all Python files in the directory
    current_dir = Path(__file__).parent
    py_files = sorted(current_dir.glob("*.py"))
    
    results = {}
    for py_file in py_files:
        if py_file.name != "main.py" and not py_file.name.startswith("_"):
            print(f"  Executing {py_file.name}...")
            result = executor.execute_python_file(str(py_file))
            results[py_file.name] = result
            if result.success:
                print(f"    ✓ Success ({result.execution_time:.3f}s)")
            else:
                print(f"    ✗ Error: {result.error}")
    
    # Cache initial data
    print("\nCaching initial data...")
    mesh.cache_data("system_status", os_interface.get_status())
    mesh.cache_data("execution_results", results)
    
    print("\n" + "="*60)
    print("Engram Proto System - Auto-Start Complete")
    print(f"Components executed: {sum(1 for r in results.values() if r.success)}/{len(results)}")
    print("System running in background...")
    
    # Keep running
    try:
        while True:
            time.sleep(60)
            # Update cache periodically
            mesh.cache_data("heartbeat", time.time())
    except KeyboardInterrupt:
        print("\nShutting down...")
        mesh.stop_mesh()
        print("Shutdown complete")


if __name__ == "__main__":
    main()
