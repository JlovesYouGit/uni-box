#!/usr/bin/env python3
"""
Intent Graph Management - DAG mapping of intents
Manages intent relationships and transitions
"""

from typing import Dict, List, Set, Optional
from dataclasses import dataclass
import json


@dataclass
class IntentNode:
    """Represents a node in the intent graph"""
    intent: str
    transitions: Dict[str, float]  # intent -> probability
    metadata: Dict[str, any]


class IntentGraph:
    """
    Intent graph management system
    
    Key Features:
    - DAG structure for intents
    - Transition probabilities
    - Intent relationships
    - Graph traversal
    """
    
    def __init__(self):
        self.nodes: Dict[str, IntentNode] = {}
        self._initialize_default_graph()
        
    def _initialize_default_graph(self) -> None:
        """Initialize default intent graph"""
        # Add default intents and transitions
        self.add_intent("start", {"search": 0.4, "navigate": 0.3, "send_message": 0.3})
        self.add_intent("search", {"navigate": 0.5, "read": 0.3, "execute": 0.2})
        self.add_intent("navigate", {"read": 0.4, "execute": 0.4, "send_message": 0.2})
        self.add_intent("send_message", {"read": 0.5, "navigate": 0.3, "execute": 0.2})
        self.add_intent("read", {"execute": 0.3, "navigate": 0.4, "search": 0.3})
        self.add_intent("execute", {"read": 0.4, "navigate": 0.3, "send_message": 0.3})
        
    def add_intent(self, intent: str, transitions: Dict[str, float] = None) -> None:
        """
        Add intent to graph
        
        Args:
            intent: Intent name
            transitions: Transition probabilities
        """
        if intent not in self.nodes:
            self.nodes[intent] = IntentNode(
                intent=intent,
                transitions=transitions or {},
                metadata={}
            )
        else:
            if transitions:
                self.nodes[intent].transitions.update(transitions)
    
    def add_transition(self, from_intent: str, to_intent: str, probability: float) -> None:
        """
        Add transition between intents
        
        Args:
            from_intent: Source intent
            to_intent: Target intent
            probability: Transition probability
        """
        if from_intent not in self.nodes:
            self.add_intent(from_intent)
        if to_intent not in self.nodes:
            self.add_intent(to_intent)
        
        self.nodes[from_intent].transitions[to_intent] = probability
    
    def get_next_intents(self, current_intent: str, top_n: int = 3) -> List[tuple]:
        """
        Get most likely next intents
        
        Args:
            current_intent: Current intent
            top_n: Number of top intents to return
            
        Returns:
            List of (intent, probability) tuples
        """
        if current_intent not in self.nodes:
            return []
        
        transitions = self.nodes[current_intent].transitions
        sorted_transitions = sorted(transitions.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_transitions[:top_n]
    
    def find_path(self, start_intent: str, end_intent: str, max_depth: int = 5) -> Optional[List[str]]:
        """
        Find path between intents using BFS
        
        Args:
            start_intent: Starting intent
            end_intent: Target intent
            max_depth: Maximum search depth
            
        Returns:
            List of intents forming the path, or None if no path found
        """
        if start_intent not in self.nodes or end_intent not in self.nodes:
            return None
        
        if start_intent == end_intent:
            return [start_intent]
        
        # BFS
        queue = [(start_intent, [start_intent])]
        visited = {start_intent}
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_depth:
                continue
            
            for next_intent in self.nodes[current].transitions.keys():
                if next_intent == end_intent:
                    return path + [next_intent]
                
                if next_intent not in visited:
                    visited.add(next_intent)
                    queue.append((next_intent, path + [next_intent]))
        
        return None
    
    def update_transition_probability(self, from_intent: str, to_intent: str, delta: float) -> None:
        """
        Update transition probability
        
        Args:
            from_intent: Source intent
            to_intent: Target intent
            delta: Probability delta
        """
        if from_intent in self.nodes and to_intent in self.nodes[from_intent].transitions:
            current = self.nodes[from_intent].transitions[to_intent]
            new_prob = max(0.0, min(1.0, current + delta))
            self.nodes[from_intent].transitions[to_intent] = new_prob
    
    def export_graph(self) -> Dict[str, any]:
        """
        Export graph to dictionary
        
        Returns:
            Graph dictionary
        """
        return {
            intent: {
                "transitions": node.transitions,
                "metadata": node.metadata
            }
            for intent, node in self.nodes.items()
        }


if __name__ == "__main__":
    # Test Intent Graph
    graph = IntentGraph()
    
    print("Intent Graph Test")
    print("="*50)
    
    # Test getting next intents
    next_intents = graph.get_next_intents("start")
    print(f"Next intents from 'start': {next_intents}")
    
    # Test path finding
    path = graph.find_path("start", "execute")
    print(f"Path from 'start' to 'execute': {path}")
    
    # Test transition update
    graph.update_transition_probability("start", "search", 0.1)
    updated = graph.get_next_intents("start")
    print(f"Updated transitions: {updated}")
    
    # Export graph
    exported = graph.export_graph()
    print(f"\nExported graph size: {len(exported)} nodes")
    
    print("\n✅ Intent Graph operational")
