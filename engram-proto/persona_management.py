#!/usr/bin/env python3
"""
Persona Management - Persona and intent packing
Manages user personas and packs intents
"""

import json
import hashlib
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class Persona:
    """Represents a user persona"""
    persona_id: str
    user_id: str
    name: str
    traits: Dict[str, float]
    preferences: Dict[str, Any]
    intent_patterns: Dict[str, float]
    created_at: float
    updated_at: float


@dataclass
class IntentPack:
    """Represents a packed intent"""
    pack_id: str
    persona_id: str
    intents: List[str]
    context: Dict[str, Any]
    timestamp: float
    signature: str


class PersonaManager:
    """
    Persona management system
    
    Key Features:
    - Persona creation and management
    - Intent pattern learning
    - Intent packing
    - Persona replication
    """
    
    def __init__(self):
        self.personas: Dict[str, Persona] = {}
        self.intent_packs: Dict[str, IntentPack] = {}
        
    def create_persona(self, user_id: str, name: str, traits: Dict[str, float] = None) -> Persona:
        """
        Create new persona
        
        Args:
            user_id: User identifier
            name: Persona name
            traits: Personality traits
            
        Returns:
            Persona object
        """
        persona_id = hashlib.md5(f"{user_id}{name}{hash(json.dumps(traits or {}, sort_keys=True))}".encode()).hexdigest()
        
        persona = Persona(
            persona_id=persona_id,
            user_id=user_id,
            name=name,
            traits=traits or self._default_traits(),
            preferences={},
            intent_patterns={},
            created_at=time.time(),
            updated_at=time.time()
        )
        
        self.personas[persona_id] = persona
        return persona
    
    def update_traits(self, persona_id: str, traits: Dict[str, float]) -> bool:
        """
        Update persona traits
        
        Args:
            persona_id: Persona identifier
            traits: Trait updates
            
        Returns:
            True if successful
        """
        if persona_id not in self.personas:
            return False
        
        self.personas[persona_id].traits.update(traits)
        self.personas[persona_id].updated_at = time.time()
        return True
    
    def update_preferences(self, persona_id: str, preferences: Dict[str, Any]) -> bool:
        """
        Update persona preferences
        
        Args:
            persona_id: Persona identifier
            preferences: Preference updates
            
        Returns:
            True if successful
        """
        if persona_id not in self.personas:
            return False
        
        self.personas[persona_id].preferences.update(preferences)
        self.personas[persona_id].updated_at = time.time()
        return True
    
    def learn_intent_pattern(self, persona_id: str, intent: str, frequency: float = 1.0) -> bool:
        """
        Learn intent pattern for persona
        
        Args:
            persona_id: Persona identifier
            intent: Intent string
            frequency: Frequency weight
            
        Returns:
            True if successful
        """
        if persona_id not in self.personas:
            return False
        
        current = self.personas[persona_id].intent_patterns.get(intent, 0.0)
        self.personas[persona_id].intent_patterns[intent] = current + frequency
        self.personas[persona_id].updated_at = time.time()
        return True
    
    def pack_intents(self, persona_id: str, intents: List[str], context: Dict[str, Any] = None) -> IntentPack:
        """
        Pack intents for persona
        
        Args:
            persona_id: Persona identifier
            intents: List of intents to pack
            context: Additional context
            
        Returns:
            Intent pack
        """
        if persona_id not in self.personas:
            raise ValueError(f"Persona not found: {persona_id}")
        
        pack_id = hashlib.md5(f"{persona_id}{json.dumps(intents, sort_keys=True)}{time.time()}".encode()).hexdigest()
        
        # Create signature
        signature_data = {
            "persona_id": persona_id,
            "intents": intents,
            "context": context or {},
            "timestamp": time.time()
        }
        signature = hashlib.sha256(json.dumps(signature_data, sort_keys=True).encode()).hexdigest()
        
        pack = IntentPack(
            pack_id=pack_id,
            persona_id=persona_id,
            intents=intents,
            context=context or {},
            timestamp=time.time(),
            signature=signature
        )
        
        self.intent_packs[pack_id] = pack
        return pack
    
    def unpack_intents(self, pack_id: str) -> Optional[IntentPack]:
        """
        Unpack intents from pack
        
        Args:
            pack_id: Pack identifier
            
        Returns:
            Intent pack or None
        """
        return self.intent_packs.get(pack_id)
    
    def verify_pack_signature(self, pack: IntentPack) -> bool:
        """
        Verify pack signature
        
        Args:
            pack: Intent pack
            
        Returns:
            True if signature valid
        """
        signature_data = {
            "persona_id": pack.persona_id,
            "intents": pack.intents,
            "context": pack.context,
            "timestamp": pack.timestamp
        }
        calculated = hashlib.sha256(json.dumps(signature_data, sort_keys=True).encode()).hexdigest()
        
        return calculated == pack.signature
    
    def get_persona(self, persona_id: str) -> Optional[Persona]:
        """
        Get persona by ID
        
        Args:
            persona_id: Persona identifier
            
        Returns:
            Persona or None
        """
        return self.personas.get(persona_id)
    
    def get_user_personas(self, user_id: str) -> List[Persona]:
        """
        Get all personas for user
        
        Args:
            user_id: User identifier
            
        Returns:
            List of personas
        """
        return [p for p in self.personas.values() if p.user_id == user_id]
    
    def get_top_intents(self, persona_id: str, top_n: int = 5) -> List[tuple]:
        """
        Get top intents for persona
        
        Args:
            persona_id: Persona identifier
            top_n: Number of top intents
            
        Returns:
            List of (intent, frequency) tuples
        """
        if persona_id not in self.personas:
            return []
        
        patterns = self.personas[persona_id].intent_patterns
        sorted_patterns = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_patterns[:top_n]
    
    def _default_traits(self) -> Dict[str, float]:
        """Default personality traits"""
        return {
            "openness": 0.5,
            "conscientiousness": 0.5,
            "extraversion": 0.5,
            "agreeableness": 0.5,
            "neuroticism": 0.5
        }
    
    def export_persona(self, persona_id: str) -> Optional[Dict[str, Any]]:
        """
        Export persona data
        
        Args:
            persona_id: Persona identifier
            
        Returns:
            Persona dictionary
        """
        persona = self.get_persona(persona_id)
        if persona:
            return asdict(persona)
        return None


if __name__ == "__main__":
    import time
    
    # Test Persona Manager
    manager = PersonaManager()
    
    print("Persona Management Test")
    print("="*50)
    
    # Create persona
    persona = manager.create_persona("user123", "Primary", {"extraversion": 0.8, "openness": 0.7})
    print(f"Created persona: {persona.name} ({persona.persona_id[:8]}...)")
    
    # Learn intent patterns
    manager.learn_intent_pattern(persona.persona_id, "send_message", 5.0)
    manager.learn_intent_pattern(persona.persona_id, "search", 3.0)
    manager.learn_intent_pattern(persona.persona_id, "navigate", 2.0)
    
    # Get top intents
    top_intents = manager.get_top_intents(persona.persona_id)
    print(f"\nTop intents: {top_intents}")
    
    # Pack intents
    pack = manager.pack_intents(persona.persona_id, ["send_message", "search"], {"context": "morning"})
    print(f"\nPacked intents: {pack.pack_id[:8]}...")
    
    # Verify signature
    is_valid = manager.verify_pack_signature(pack)
    print(f"Signature valid: {is_valid}")
    
    # Export persona
    exported = manager.export_persona(persona.persona_id)
    print(f"\nExported persona: {exported['name']}")
    
    print("\n✅ Persona Management operational")
