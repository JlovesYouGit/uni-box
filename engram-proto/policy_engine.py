#!/usr/bin/env python3
"""
Policy Engine - Routing decisions (local/mesh/server)
Makes intelligent routing decisions based on policies
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class RoutingPolicy:
    """Represents a routing policy"""
    name: str
    conditions: Dict[str, Any]
    actions: Dict[str, Any]
    priority: int


class PolicyEngine:
    """
    Policy engine for routing decisions
    
    Key Features:
    - Policy-based routing
    - Condition evaluation
    - Action execution
    - Priority management
    """
    
    def __init__(self):
        self.policies: List[RoutingPolicy] = []
        self._initialize_default_policies()
        
    def _initialize_default_policies(self) -> None:
        """Initialize default routing policies"""
        # Offline policy
        self.add_policy(RoutingPolicy(
            name="offline_policy",
            conditions={"offline": True},
            actions={"route": "local", "reason": "offline_mode"},
            priority=100
        ))
        
        # Private data policy
        self.add_policy(RoutingPolicy(
            name="private_data_policy",
            conditions={"private": True},
            actions={"route": "local", "reason": "private_data"},
            priority=90
        ))
        
        # Low battery policy
        self.add_policy(RoutingPolicy(
            name="low_battery_policy",
            conditions={"battery_below": 0.3},
            actions={"route": "local", "reason": "low_battery"},
            priority=80
        ))
        
        # High latency policy
        self.add_policy(RoutingPolicy(
            name="high_latency_policy",
            conditions={"latency_above": 100},
            actions={"route": "mesh", "reason": "high_latency"},
            priority=70
        ))
        
        # Default policy
        self.add_policy(RoutingPolicy(
            name="default_policy",
            conditions={},
            actions={"route": "server", "reason": "default"},
            priority=0
        ))
    
    def add_policy(self, policy: RoutingPolicy) -> None:
        """
        Add routing policy
        
        Args:
            policy: Policy to add
        """
        self.policies.append(policy)
        # Sort by priority (highest first)
        self.policies.sort(key=lambda p: p.priority, reverse=True)
    
    def evaluate_routing(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate routing decision based on policies
        
        Args:
            context: Context dictionary
            
        Returns:
            Routing decision
        """
        for policy in self.policies:
            if self._evaluate_conditions(policy.conditions, context):
                return {
                    "route": policy.actions["route"],
                    "reason": policy.actions["reason"],
                    "policy": policy.name
                }
        
        # Default fallback
        return {
            "route": "server",
            "reason": "no_policy_matched",
            "policy": "fallback"
        }
    
    def _evaluate_conditions(self, conditions: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """
        Evaluate policy conditions
        
        Args:
            conditions: Policy conditions
            context: Context dictionary
            
        Returns:
            True if all conditions match
        """
        for key, value in conditions.items():
            if key not in context:
                return False
            
            if key == "offline":
                if context[key] != value:
                    return False
            elif key == "private":
                if context[key] != value:
                    return False
            elif key == "battery_below":
                if context.get("battery", 1.0) >= value:
                    return False
            elif key == "latency_above":
                if context.get("latency", 0) <= value:
                    return False
            else:
                if context[key] != value:
                    return False
        
        return True
    
    def remove_policy(self, policy_name: str) -> bool:
        """
        Remove policy by name
        
        Args:
            policy_name: Policy name
            
        Returns:
            True if removed
        """
        for i, policy in enumerate(self.policies):
            if policy.name == policy_name:
                self.policies.pop(i)
                return True
        return False
    
    def get_policies(self) -> List[RoutingPolicy]:
        """
        Get all policies
        
        Returns:
            List of policies
        """
        return self.policies.copy()
    
    def update_policy_priority(self, policy_name: str, new_priority: int) -> bool:
        """
        Update policy priority
        
        Args:
            policy_name: Policy name
            new_priority: New priority value
            
        Returns:
            True if updated
        """
        for policy in self.policies:
            if policy.name == policy_name:
                policy.priority = new_priority
                self.policies.sort(key=lambda p: p.priority, reverse=True)
                return True
        return False


if __name__ == "__main__":
    # Test Policy Engine
    engine = PolicyEngine()
    
    print("Policy Engine Test")
    print("="*50)
    
    # Test offline context
    context1 = {"offline": True, "battery": 0.5, "latency": 50}
    decision1 = engine.evaluate_routing(context1)
    print(f"Offline context: {decision1}")
    
    # Test low battery context
    context2 = {"offline": False, "battery": 0.2, "latency": 50}
    decision2 = engine.evaluate_routing(context2)
    print(f"Low battery context: {decision2}")
    
    # Test private data context
    context3 = {"offline": False, "private": True, "battery": 0.8}
    decision3 = engine.evaluate_routing(context3)
    print(f"Private data context: {decision3}")
    
    # Test normal context
    context4 = {"offline": False, "battery": 0.8, "latency": 30}
    decision4 = engine.evaluate_routing(context4)
    print(f"Normal context: {decision4}")
    
    # Get policies
    policies = engine.get_policies()
    print(f"\nTotal policies: {len(policies)}")
    
    print("\n✅ Policy Engine operational")
