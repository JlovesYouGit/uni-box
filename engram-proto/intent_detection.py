#!/usr/bin/env python3
"""
Intent Detection System - Detect user intents
Analyzes user input to detect underlying intents
"""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class Intent:
    """Represents a detected intent"""
    name: str
    confidence: float
    entities: Dict[str, Any]
    context: Dict[str, Any]


class IntentDetector:
    """
    Intent detection system
    
    Key Features:
    - Pattern-based intent detection
    - Entity extraction
    - Context awareness
    - Confidence scoring
    """
    
    def __init__(self):
        self.intent_patterns = self._build_intent_patterns()
        
    def _build_intent_patterns(self) -> Dict[str, List[str]]:
        """Build intent pattern dictionary"""
        return {
            "send_message": [
                r"send.*message",
                r"reply.*to",
                r"write.*email",
                r"compose.*message"
            ],
            "search": [
                r"search.*for",
                r"find.*",
                r"look.*up",
                r"google.*"
            ],
            "navigate": [
                r"go.*to",
                r"open.*",
                r"navigate.*to",
                r"visit.*"
            ],
            "execute": [
                r"run.*",
                r"execute.*",
                r"start.*",
                r"launch.*"
            ],
            "read": [
                r"read.*",
                r"show.*me",
                r"display.*",
                r"view.*"
            ]
        }
    
    def detect_intent(self, text: str, context: Dict[str, Any] = None) -> Intent:
        """
        Detect intent from text
        
        Args:
            text: Input text
            context: Additional context
            
        Returns:
            Detected intent
        """
        context = context or {}
        text_lower = text.lower()
        
        best_intent = None
        best_confidence = 0.0
        
        # Check each intent pattern
        for intent_name, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    # Calculate confidence based on match quality
                    confidence = self._calculate_confidence(pattern, text_lower)
                    
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_intent = intent_name
        
        # Extract entities
        entities = self._extract_entities(text)
        
        # Create intent object
        if best_intent:
            return Intent(
                name=best_intent,
                confidence=best_confidence,
                entities=entities,
                context=context
            )
        else:
            return Intent(
                name="unknown",
                confidence=0.0,
                entities=entities,
                context=context
            )
    
    def _calculate_confidence(self, pattern: str, text: str) -> float:
        """
        Calculate confidence score for pattern match
        
        Args:
            pattern: Matched pattern
            text: Input text
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        match = re.search(pattern, text)
        if match:
            # Confidence based on match length relative to text length
            match_length = len(match.group())
            text_length = len(text)
            return min(match_length / text_length, 1.0)
        return 0.0
    
    def _extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract entities from text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of entities
        """
        entities = {}
        
        # Extract URLs
        urls = re.findall(r'https?://\S+', text)
        if urls:
            entities["urls"] = urls
        
        # Extract email addresses
        emails = re.findall(r'\S+@\S+', text)
        if emails:
            entities["emails"] = emails
        
        # Extract numbers
        numbers = re.findall(r'\d+', text)
        if numbers:
            entities["numbers"] = [int(n) for n in numbers]
        
        # Extract quoted text
        quotes = re.findall(r'"([^"]*)"', text)
        if quotes:
            entities["quotes"] = quotes
        
        return entities
    
    def detect_intents_batch(self, texts: List[str]) -> List[Intent]:
        """
        Detect intents for multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            List of detected intents
        """
        return [self.detect_intent(text) for text in texts]


if __name__ == "__main__":
    # Test Intent Detector
    detector = IntentDetector()
    
    print("Intent Detection Test")
    print("="*50)
    
    # Test various inputs
    test_inputs = [
        "Send a message to John",
        "Search for restaurants nearby",
        "Go to the settings page",
        "Run the backup script",
        "Show me the weather"
    ]
    
    for text in test_inputs:
        intent = detector.detect_intent(text)
        print(f"\nInput: {text}")
        print(f"Intent: {intent.name} (confidence: {intent.confidence:.2f})")
        print(f"Entities: {intent.entities}")
    
    print("\n✅ Intent Detection operational")
