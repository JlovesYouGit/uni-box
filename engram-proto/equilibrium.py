#!/usr/bin/env python3
"""
Equilibrium Calculation - Load balancing logic
Calculates equilibrium ratio for network scaling
"""

import time
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class NodeLoad:
    """Represents node load information"""
    node_id: str
    current_sessions: int
    max_capacity: int
    cpu_usage: float
    memory_usage: float


class EquilibriumCalculator:
    """
    Equilibrium calculation system
    
    Key Features:
    - Load ratio calculation
    - Capacity management
    - Load balancing
    - Scaling decisions
    """
    
    def __init__(self, max_capacity_per_node: int = 1000):
        self.max_capacity_per_node = max_capacity_per_node
        self.nodes: Dict[str, NodeLoad] = {}
        
    def register_node(self, node_id: str, max_capacity: int = None) -> None:
        """
        Register node
        
        Args:
            node_id: Node identifier
            max_capacity: Maximum capacity (uses default if None)
        """
        capacity = max_capacity or self.max_capacity_per_node
        self.nodes[node_id] = NodeLoad(
            node_id=node_id,
            current_sessions=0,
            max_capacity=capacity,
            cpu_usage=0.0,
            memory_usage=0.0
        )
    
    def update_node_load(self, node_id: str, sessions: int, cpu: float, memory: float) -> None:
        """
        Update node load
        
        Args:
            node_id: Node identifier
            sessions: Current session count
            cpu: CPU usage (0.0 to 1.0)
            memory: Memory usage (0.0 to 1.0)
        """
        if node_id in self.nodes:
            self.nodes[node_id].current_sessions = sessions
            self.nodes[node_id].cpu_usage = cpu
            self.nodes[node_id].memory_usage = memory
    
    def calculate_load_ratio(self, node_id: str) -> float:
        """
        Calculate load ratio for node
        
        Args:
            node_id: Node identifier
            
        Returns:
            Load ratio (0.0 to 1.0+)
        """
        if node_id not in self.nodes:
            return 0.0
        
        node = self.nodes[node_id]
        return node.current_sessions / node.max_capacity
    
    def calculate_global_equilibrium(self) -> float:
        """
        Calculate global equilibrium ratio
        
        Returns:
            Global equilibrium ratio
        """
        if not self.nodes:
            return 0.0
        
        total_sessions = sum(node.current_sessions for node in self.nodes.values())
        total_capacity = sum(node.max_capacity for node in self.nodes.values())
        
        return total_sessions / total_capacity if total_capacity > 0 else 0.0
    
    def find_least_loaded_node(self) -> Optional[str]:
        """
        Find least loaded node
        
        Returns:
            Node ID or None
        """
        if not self.nodes:
            return None
        
        least_loaded = min(self.nodes.values(), key=lambda n: self.calculate_load_ratio(n.node_id))
        return least_loaded.node_id
    
    def should_scale_up(self, threshold: float = 0.8) -> bool:
        """
        Determine if system should scale up
        
        Args:
            threshold: Load threshold
            
        Returns:
            True if should scale up
        """
        equilibrium = self.calculate_global_equilibrium()
        return equilibrium > threshold
    
    def get_load_distribution(self) -> Dict[str, float]:
        """
        Get load distribution across nodes
        
        Returns:
            Dictionary of node_id -> load_ratio
        """
        return {
            node_id: self.calculate_load_ratio(node_id)
            for node_id in self.nodes.keys()
        }


if __name__ == "__main__":
    # Test Equilibrium Calculator
    calculator = EquilibriumCalculator()
    
    print("Equilibrium Calculator Test")
    print("="*50)
    
    # Register nodes
    calculator.register_node("node1", 100)
    calculator.register_node("node2", 100)
    calculator.register_node("node3", 100)
    
    # Update loads
    calculator.update_node_load("node1", 80, 0.7, 0.6)
    calculator.update_node_load("node2", 50, 0.4, 0.3)
    calculator.update_node_load("node3", 30, 0.2, 0.2)
    
    # Calculate ratios
    ratio1 = calculator.calculate_load_ratio("node1")
    print(f"Node 1 load ratio: {ratio1:.2f}")
    
    # Global equilibrium
    global_eq = calculator.calculate_global_equilibrium()
    print(f"Global equilibrium: {global_eq:.2f}")
    
    # Find least loaded
    least_loaded = calculator.find_least_loaded_node()
    print(f"Least loaded node: {least_loaded}")
    
    # Should scale up?
    should_scale = calculator.should_scale_up()
    print(f"Should scale up: {should_scale}")
    
    # Load distribution
    distribution = calculator.get_load_distribution()
    print(f"\nLoad distribution: {distribution}")
    
    print("\n✅ Equilibrium Calculator operational")
