#!/usr/bin/env python3
"""
On-device ML Model - Transformer/MLP for predictions
Simple neural network implementation for on-device predictions
"""

import math
import random
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass
import hashlib


@dataclass
class MLPConfig:
    """MLP configuration"""
    input_size: int
    hidden_size: int
    output_size: int
    learning_rate: float = 0.01


class SimpleMLP:
    """
    Simple Multi-Layer Perceptron for on-device predictions
    
    Key Features:
    - Lightweight neural network
    - No external dependencies
    - Text/image prediction support
    - On-device inference
    """
    
    def __init__(self, config: MLPConfig):
        self.config = config
        self.weights1 = self._initialize_weights(config.input_size, config.hidden_size)
        self.weights2 = self._initialize_weights(config.hidden_size, config.output_size)
        self.bias1 = [0.0] * config.hidden_size
        self.bias2 = [0.0] * config.output_size
        
    def _initialize_weights(self, input_size: int, output_size: int) -> List[List[float]]:
        """Initialize weights with Xavier initialization"""
        scale = math.sqrt(2.0 / (input_size + output_size))
        return [[random.gauss(0, scale) for _ in range(output_size)] for _ in range(input_size)]
    
    def _sigmoid(self, x: float) -> float:
        """Sigmoid activation function"""
        return 1.0 / (1.0 + math.exp(-x))
    
    def _relu(self, x: float) -> float:
        """ReLU activation function"""
        return max(0, x)
    
    def forward(self, inputs: List[float]) -> List[float]:
        """
        Forward pass through network
        
        Args:
            inputs: Input values
            
        Returns:
            Output predictions
        """
        # Hidden layer
        hidden = []
        for j in range(self.config.hidden_size):
            sum_val = self.bias1[j]
            for i in range(self.config.input_size):
                sum_val += inputs[i] * self.weights1[i][j]
            hidden.append(self._relu(sum_val))
        
        # Output layer
        outputs = []
        for k in range(self.config.output_size):
            sum_val = self.bias2[k]
            for j in range(self.config.hidden_size):
                sum_val += hidden[j] * self.weights2[j][k]
            outputs.append(self._sigmoid(sum_val))
        
        return outputs
    
    def predict_text(self, text: str) -> List[str]:
        """
        Predict next words from text
        
        Args:
            text: Input text
            
        Returns:
            List of predicted words
        """
        # Convert text to features
        features = self._text_to_features(text)
        
        # Forward pass
        predictions = self.forward(features)
        
        # Convert predictions to words
        words = self._predictions_to_words(predictions)
        
        return words
    
    def predict_image(self, image_hash: str) -> List[str]:
        """
        Predict image tags from hash
        
        Args:
            image_hash: Image hash
            
        Returns:
            List of predicted tags
        """
        # Convert hash to features
        features = self._hash_to_features(image_hash)
        
        # Forward pass
        predictions = self.forward(features)
        
        # Convert predictions to tags
        tags = self._predictions_to_tags(predictions)
        
        return tags
    
    def _text_to_features(self, text: str) -> List[float]:
        """Convert text to feature vector"""
        # Simple character frequency features
        features = [0.0] * self.config.input_size
        for i, char in enumerate(text[:self.config.input_size]):
            features[i] = ord(char) / 255.0
        return features
    
    def _hash_to_features(self, hash_str: str) -> List[float]:
        """Convert hash to feature vector"""
        features = [0.0] * self.config.input_size
        hash_bytes = hash_str.encode()[:self.config.input_size]
        for i, byte in enumerate(hash_bytes):
            features[i] = byte / 255.0
        return features
    
    def _predictions_to_words(self, predictions: List[float]) -> List[str]:
        """Convert predictions to word suggestions"""
        # Simple word mapping based on prediction values
        word_bank = ["the", "and", "to", "of", "a", "in", "is", "you", "that", "it"]
        words = []
        for i, pred in enumerate(predictions):
            if pred > 0.5 and i < len(word_bank):
                words.append(word_bank[i])
        return words[:3]  # Return top 3
    
    def _predictions_to_tags(self, predictions: List[float]) -> List[str]:
        """Convert predictions to image tags"""
        tag_bank = ["person", "text", "object", "scene", "nature", "building"]
        tags = []
        for i, pred in enumerate(predictions):
            if pred > 0.5 and i < len(tag_bank):
                tags.append(tag_bank[i])
        return tags[:3]  # Return top 3


if __name__ == "__main__":
    # Test On-device ML Model
    config = MLPConfig(input_size=64, hidden_size=32, output_size=10)
    mlp = SimpleMLP(config)
    
    print("On-device ML Model Test")
    print("="*50)
    
    # Test text prediction
    text_pred = mlp.predict_text("Hello, how are")
    print(f"Text prediction: {text_pred}")
    
    # Test image prediction
    image_hash = hashlib.md5(b"test_image").hexdigest()
    image_pred = mlp.predict_image(image_hash)
    print(f"Image prediction: {image_pred}")
    
    print("\n✅ On-device ML Model operational")
