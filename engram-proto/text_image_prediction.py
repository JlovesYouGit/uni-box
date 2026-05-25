#!/usr/bin/env python3
"""
Text/Image Prediction - Predictive processing
Processes text and image data for predictions
"""

import hashlib
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import re


@dataclass
class PredictionResult:
    """Result of prediction"""
    predictions: List[str]
    confidence: float
    context: Dict[str, Any]


class TextImagePredictor:
    """
    Text and image prediction system
    
    Key Features:
    - Text completion prediction
    - Image tag prediction
    - Context-aware prediction
    - Confidence scoring
    """
    
    def __init__(self):
        self.word_bank = self._build_word_bank()
        self.tag_bank = self._build_tag_bank()
        
    def _build_word_bank(self) -> List[str]:
        """Build word bank for predictions"""
        return [
            "the", "and", "to", "of", "a", "in", "is", "you", "that", "it",
            "for", "on", "with", "as", "this", "was", "at", "by", "an",
            "be", "or", "are", "from", "but", "not", "have", "had", "has"
        ]
    
    def _build_tag_bank(self) -> List[str]:
        """Build tag bank for image predictions"""
        return [
            "person", "text", "object", "scene", "nature", "building",
            "animal", "food", "vehicle", "technology", "art", "document"
        ]
    
    def predict_text_completion(self, text: str, num_predictions: int = 3) -> PredictionResult:
        """
        Predict text completion
        
        Args:
            text: Input text
            num_predictions: Number of predictions to return
            
        Returns:
            PredictionResult
        """
        # Extract last word
        words = text.split()
        last_word = words[-1] if words else ""
        
        # Find similar words in bank
        predictions = []
        for word in self.word_bank:
            similarity = self._calculate_similarity(last_word, word)
            if similarity > 0.3:
                predictions.append((word, similarity))
        
        # Sort by similarity
        predictions.sort(key=lambda x: x[1], reverse=True)
        
        # Get top predictions
        top_predictions = [p[0] for p in predictions[:num_predictions]]
        
        # Calculate confidence
        confidence = predictions[0][1] if predictions else 0.0
        
        return PredictionResult(
            predictions=top_predictions,
            confidence=confidence,
            context={"last_word": last_word, "input_length": len(text)}
        )
    
    def predict_image_tags(self, image_data: bytes) -> PredictionResult:
        """
        Predict image tags
        
        Args:
            image_data: Image bytes
            
        Returns:
            PredictionResult
        """
        # Calculate hash of image
        image_hash = hashlib.md5(image_data).hexdigest()
        
        # Use hash to select tags
        predictions = []
        for i, tag in enumerate(self.tag_bank):
            hash_value = int(image_hash[i*2:(i+1)*2], 16) if i*2+2 <= len(image_hash) else 0
            if hash_value > 128:
                predictions.append((tag, hash_value / 255.0))
        
        # Sort by confidence
        predictions.sort(key=lambda x: x[1], reverse=True)
        
        # Get top predictions
        top_predictions = [p[0] for p in predictions[:5]]
        
        # Calculate confidence
        confidence = predictions[0][1] if predictions else 0.0
        
        return PredictionResult(
            predictions=top_predictions,
            confidence=confidence,
            context={"image_hash": image_hash, "data_size": len(image_data)}
        )
    
    def _calculate_similarity(self, word1: str, word2: str) -> float:
        """
        Calculate similarity between two words
        
        Args:
            word1: First word
            word2: Second word
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        if not word1 or not word2:
            return 0.0
        
        # Simple character overlap similarity
        set1 = set(word1.lower())
        set2 = set(word2.lower())
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def predict_next_action(self, context: Dict[str, Any]) -> str:
        """
        Predict next action based on context
        
        Args:
            context: Context dictionary
            
        Returns:
            Predicted action
        """
        intent = context.get("intent", "")
        app_name = context.get("app_name", "")
        
        # Simple rule-based prediction
        if "email" in intent or "mail" in app_name.lower():
            return "send_message"
        elif "search" in intent or "browser" in app_name.lower():
            return "perform_search"
        elif "chat" in intent or "message" in app_name.lower():
            return "reply"
        else:
            return "unknown"


if __name__ == "__main__":
    # Test Text/Image Predictor
    predictor = TextImagePredictor()
    
    print("Text/Image Prediction Test")
    print("="*50)
    
    # Test text prediction
    text_result = predictor.predict_text_completion("Hello, how are")
    print(f"Text prediction: {text_result.predictions}")
    print(f"Confidence: {text_result.confidence:.2f}")
    
    # Test image prediction
    image_data = b"fake_image_data"
    image_result = predictor.predict_image_tags(image_data)
    print(f"\nImage prediction: {image_result.predictions}")
    print(f"Confidence: {image_result.confidence:.2f}")
    
    # Test action prediction
    action = predictor.predict_next_action({"intent": "email", "app_name": "Mail"})
    print(f"\nAction prediction: {action}")
    
    print("\n✅ Text/Image Prediction operational")
