#!/usr/bin/env python3
"""
Decision Tracking - Log active decisions
Tracks and logs user decisions for learning
"""

import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class Decision:
    """Represents a decision"""
    decision_id: str
    user_id: str
    device_id: str
    context: Dict[str, Any]
    action: str
    outcome: str
    timestamp: float
    confidence: float


class DecisionTracker:
    """
    Decision tracking system
    
    Key Features:
    - Decision logging
    - Context tracking
    - Outcome recording
    - Confidence scoring
    """
    
    def __init__(self):
        self.decisions: Dict[str, Decision] = {}
        self.user_decisions: Dict[str, List[str]] = {}
        
    def log_decision(self, user_id: str, device_id: str, context: Dict[str, Any], 
                    action: str, outcome: str = "pending", confidence: float = 0.5) -> str:
        """
        Log a decision
        
        Args:
            user_id: User identifier
            device_id: Device identifier
            context: Decision context
            action: Action taken
            outcome: Decision outcome
            confidence: Confidence score
            
        Returns:
            Decision ID
        """
        import hashlib
        decision_id = hashlib.md5(f"{user_id}{device_id}{time.time()}".encode()).hexdigest()
        
        decision = Decision(
            decision_id=decision_id,
            user_id=user_id,
            device_id=device_id,
            context=context,
            action=action,
            outcome=outcome,
            timestamp=time.time(),
            confidence=confidence
        )
        
        self.decisions[decision_id] = decision
        
        if user_id not in self.user_decisions:
            self.user_decisions[user_id] = []
        self.user_decisions[user_id].append(decision_id)
        
        return decision_id
    
    def update_outcome(self, decision_id: str, outcome: str) -> bool:
        """
        Update decision outcome
        
        Args:
            decision_id: Decision identifier
            outcome: New outcome
            
        Returns:
            True if successful
        """
        if decision_id in self.decisions:
            self.decisions[decision_id].outcome = outcome
            return True
        return False
    
    def get_decision(self, decision_id: str) -> Optional[Decision]:
        """
        Get decision by ID
        
        Args:
            decision_id: Decision identifier
            
        Returns:
            Decision or None
        """
        return self.decisions.get(decision_id)
    
    def get_user_decisions(self, user_id: str, limit: int = 100) -> List[Decision]:
        """
        Get decisions for user
        
        Args:
            user_id: User identifier
            limit: Maximum number of decisions
            
        Returns:
            List of decisions
        """
        if user_id not in self.user_decisions:
            return []
        
        decision_ids = self.user_decisions[user_id][-limit:]
        return [self.decisions[did] for did in decision_ids if did in self.decisions]
    
    def get_decisions_by_context(self, context_key: str, context_value: Any) -> List[Decision]:
        """
        Get decisions matching context
        
        Args:
            context_key: Context key
            context_value: Context value
            
        Returns:
            List of matching decisions
        """
        matching = []
        
        for decision in self.decisions.values():
            if decision.context.get(context_key) == context_value:
                matching.append(decision)
        
        return matching
    
    def get_decision_statistics(self, user_id: str) -> Dict[str, Any]:
        """
        Get decision statistics for user
        
        Args:
            user_id: User identifier
            
        Returns:
            Statistics dictionary
        """
        decisions = self.get_user_decisions(user_id)
        
        if not decisions:
            return {"total_decisions": 0}
        
        # Count outcomes
        outcomes = {}
        for decision in decisions:
            outcomes[decision.outcome] = outcomes.get(decision.outcome, 0) + 1
        
        # Calculate average confidence
        avg_confidence = sum(d.confidence for d in decisions) / len(decisions)
        
        # Count actions
        actions = {}
        for decision in decisions:
            actions[decision.action] = actions.get(decision.action, 0) + 1
        
        return {
            "total_decisions": len(decisions),
            "outcomes": outcomes,
            "average_confidence": avg_confidence,
            "actions": actions
        }
    
    def export_decisions(self, user_id: str = None) -> List[Dict[str, Any]]:
        """
        Export decisions
        
        Args:
            user_id: User identifier (None for all)
            
        Returns:
            List of decision dictionaries
        """
        if user_id:
            decisions = self.get_user_decisions(user_id)
        else:
            decisions = list(self.decisions.values())
        
        return [asdict(d) for d in decisions]


if __name__ == "__main__":
    # Test Decision Tracker
    tracker = DecisionTracker()
    
    print("Decision Tracking Test")
    print("="*50)
    
    # Log decisions
    decision1 = tracker.log_decision(
        "user123", "device1",
        {"intent": "send_message", "app": "Messages"},
        "send",
        "success",
        0.9
    )
    print(f"Logged decision: {decision1[:8]}...")
    
    decision2 = tracker.log_decision(
        "user123", "device1",
        {"intent": "search", "app": "Browser"},
        "search",
        "pending",
        0.7
    )
    print(f"Logged decision: {decision2[:8]}...")
    
    # Get user decisions
    user_decisions = tracker.get_user_decisions("user123")
    print(f"\nUser decisions: {len(user_decisions)}")
    
    # Get statistics
    stats = tracker.get_decision_statistics("user123")
    print(f"Statistics: {stats}")
    
    # Update outcome
    tracker.update_outcome(decision2, "success")
    updated = tracker.get_decision(decision2)
    print(f"\nUpdated outcome: {updated.outcome}")
    
    print("\n✅ Decision Tracking operational")
