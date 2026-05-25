#!/usr/bin/env python3
"""
Embedding Generation - Text+image feature embeddings
Generates feature embeddings for text and image data
"""

import hashlib
import math
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Embedding:
    """Represents an embedding vector"""
    vector: List[float]
    dimension: int
    source: str


class EmbeddingGenerator:
    """
    Embedding generation system
    
    Key Features:
    - Text embedding generation
    - Image embedding generation
    - Feature extraction
    - Vector normalization
    """
    
    def __init__(self, embedding_dim: int = 128):
        self.embedding_dim = embedding_dim
        
    def generate_text_embedding(self, text: str) -> Embedding:
        """
        Generate text embedding
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector
        """
        # Simple hash-based embedding
        vector = [0.0] * self.embedding_dim
        
        for i, char in enumerate(text):
            index = i % self.embedding_dim
            vector[index] = (vector[index] + ord(char)) / 255.0
        
        # Normalize
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]
        
        return Embedding(
            vector=vector,
            dimension=self.embedding_dim,
            source="text"
        )
    
    def generate_image_embedding(self, image_data: bytes) -> Embedding:
        """
        Generate image embedding
        
        Args:
            image_data: Image bytes
            
        Returns:
            Embedding vector
        """
        # Hash-based embedding from image data
        image_hash = hashlib.sha256(image_data).hexdigest()
        vector = [0.0] * self.embedding_dim
        
        for i, char in enumerate(image_hash):
            index = i % self.embedding_dim
            vector[index] = (vector[index] + int(char, 16)) / 15.0
        
        # Normalize
        norm = math.sqrt(sum(v * v for v in vector))
        if norm > 0:
            vector = [v / norm for v in vector]
        
        return Embedding(
            vector=vector,
            dimension=self.embedding_dim,
            source="image"
        )
    
    def generate_combined_embedding(self, text: str, image_data: bytes) -> Embedding:
        """
        Generate combined text+image embedding
        
        Args:
            text: Input text
            image_data: Image bytes
            
        Returns:
            Combined embedding vector
        """
        text_emb = self.generate_text_embedding(text)
        image_emb = self.generate_image_embedding(image_data)
        
        # Average the embeddings
        combined_vector = [
            (text_emb.vector[i] + image_emb.vector[i]) / 2.0
            for i in range(self.embedding_dim)
        ]
        
        return Embedding(
            vector=combined_vector,
            dimension=self.embedding_dim,
            source="combined"
        )
    
    def cosine_similarity(self, emb1: Embedding, emb2: Embedding) -> float:
        """
        Calculate cosine similarity between embeddings
        
        Args:
            emb1: First embedding
            emb2: Second embedding
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        dot_product = sum(a * b for a, b in zip(emb1.vector, emb2.vector))
        norm1 = math.sqrt(sum(a * a for a in emb1.vector))
        norm2 = math.sqrt(sum(b * b for b in emb2.vector))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)


if __name__ == "__main__":
    # Test Embedding Generator
    generator = EmbeddingGenerator()
    
    print("Embedding Generator Test")
    print("="*50)
    
    # Test text embedding
    text_emb = generator.generate_text_embedding("Hello, world!")
    print(f"Text embedding dimension: {text_emb.dimension}")
    print(f"First 5 values: {text_emb.vector[:5]}")
    
    # Test image embedding
    image_data = b"fake_image_data"
    image_emb = generator.generate_image_embedding(image_data)
    print(f"\nImage embedding dimension: {image_emb.dimension}")
    print(f"First 5 values: {image_emb.vector[:5]}")
    
    # Test combined embedding
    combined_emb = generator.generate_combined_embedding("Hello", image_data)
    print(f"\nCombined embedding dimension: {combined_emb.dimension}")
    print(f"First 5 values: {combined_emb.vector[:5]}")
    
    # Test similarity
    similarity = generator.cosine_similarity(text_emb, image_emb)
    print(f"\nCosine similarity: {similarity:.4f}")
    
    print("\n✅ Embedding Generator operational")
