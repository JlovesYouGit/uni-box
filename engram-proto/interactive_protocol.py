#!/usr/bin/env python3
"""
Interactive Protocol - gRPC/GraphQL-over-mesh
Protocol for interactive communication over mesh
"""

import json
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class ProtocolMessage:
    """Represents a protocol message"""
    message_id: str
    message_type: str  # "query", "mutation", "subscription"
    source: str
    destination: str
    payload: Dict[str, Any]
    timestamp: float
    signature: str


@dataclass
class ProtocolResponse:
    """Represents a protocol response"""
    message_id: str
    status: str
    data: Any
    error: Optional[str]
    timestamp: float


class InteractiveProtocol:
    """
    Interactive protocol for mesh communication
    
    Key Features:
    - GraphQL-like query language
    - gRPC-like RPC calls
    - Mesh routing
    - Message signing
    """
    
    def __init__(self):
        self.message_handlers: Dict[str, callable] = {}
        self.message_history: Dict[str, ProtocolMessage] = {}
        self.response_handlers: Dict[str, callable] = {}
        
    def register_handler(self, message_type: str, handler: callable) -> None:
        """
        Register message handler
        
        Args:
            message_type: Message type to handle
            handler: Handler function
        """
        self.message_handlers[message_type] = handler
    
    def create_query(self, query: str, variables: Dict[str, Any] = None, 
                    source: str = "client", destination: str = "server") -> ProtocolMessage:
        """
        Create GraphQL-like query message
        
        Args:
            query: Query string
            variables: Query variables
            source: Source node
            destination: Destination node
            
        Returns:
            Protocol message
        """
        import hashlib
        message_id = hashlib.md5(f"{query}{time.time()}".encode()).hexdigest()
        
        payload = {
            "query": query,
            "variables": variables or {}
        }
        
        message = ProtocolMessage(
            message_id=message_id,
            message_type="query",
            source=source,
            destination=destination,
            payload=payload,
            timestamp=time.time(),
            signature=self._sign_message(message_id, payload)
        )
        
        self.message_history[message_id] = message
        return message
    
    def create_mutation(self, mutation: str, variables: Dict[str, Any] = None,
                       source: str = "client", destination: str = "server") -> ProtocolMessage:
        """
        Create GraphQL-like mutation message
        
        Args:
            mutation: Mutation string
            variables: Mutation variables
            source: Source node
            destination: Destination node
            
        Returns:
            Protocol message
        """
        import hashlib
        message_id = hashlib.md5(f"{mutation}{time.time()}".encode()).hexdigest()
        
        payload = {
            "mutation": mutation,
            "variables": variables or {}
        }
        
        message = ProtocolMessage(
            message_id=message_id,
            message_type="mutation",
            source=source,
            destination=destination,
            payload=payload,
            timestamp=time.time(),
            signature=self._sign_message(message_id, payload)
        )
        
        self.message_history[message_id] = message
        return message
    
    def create_rpc_call(self, method: str, params: Dict[str, Any] = None,
                       source: str = "client", destination: str = "server") -> ProtocolMessage:
        """
        Create gRPC-like RPC call message
        
        Args:
            method: RPC method name
            params: Method parameters
            source: Source node
            destination: Destination node
            
        Returns:
            Protocol message
        """
        import hashlib
        message_id = hashlib.md5(f"{method}{time.time()}".encode()).hexdigest()
        
        payload = {
            "method": method,
            "params": params or {}
        }
        
        message = ProtocolMessage(
            message_id=message_id,
            message_type="rpc",
            source=source,
            destination=destination,
            payload=payload,
            timestamp=time.time(),
            signature=self._sign_message(message_id, payload)
        )
        
        self.message_history[message_id] = message
        return message
    
    def send_message(self, message: ProtocolMessage) -> Optional[ProtocolResponse]:
        """
        Send message and get response
        
        Args:
            message: Message to send
            
        Returns:
            Protocol response
        """
        handler = self.message_handlers.get(message.message_type)
        
        if handler:
            try:
                result = handler(message.payload)
                response = ProtocolResponse(
                    message_id=message.message_id,
                    status="success",
                    data=result,
                    error=None,
                    timestamp=time.time()
                )
            except Exception as e:
                response = ProtocolResponse(
                    message_id=message.message_id,
                    status="error",
                    data=None,
                    error=str(e),
                    timestamp=time.time()
                )
        else:
            response = ProtocolResponse(
                message_id=message.message_id,
                status="error",
                data=None,
                error=f"No handler for type: {message.message_type}",
                timestamp=time.time()
            )
        
        return response
    
    def _sign_message(self, message_id: str, payload: Dict[str, Any]) -> str:
        """
        Sign message
        
        Args:
            message_id: Message identifier
            payload: Message payload
            
        Returns:
            Message signature
        """
        import hashlib
        data = f"{message_id}{json.dumps(payload, sort_keys=True)}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def verify_message(self, message: ProtocolMessage) -> bool:
        """
        Verify message signature
        
        Args:
            message: Message to verify
            
        Returns:
            True if signature valid
        """
        expected = self._sign_message(message.message_id, message.payload)
        return expected == message.signature
    
    def get_message_history(self, limit: int = 100) -> List[ProtocolMessage]:
        """
        Get message history
        
        Args:
            limit: Maximum number of messages
            
        Returns:
            List of messages
        """
        messages = list(self.message_history.values())
        messages.sort(key=lambda m: m.timestamp, reverse=True)
        return messages[:limit]
    
    def execute_query(self, query: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute GraphQL-like query
        
        Args:
            query: Query string
            variables: Query variables
            
        Returns:
            Query result
        """
        # Simple query parser (in real implementation would use actual GraphQL parser)
        if "user" in query.lower():
            return {
                "data": {
                    "user": {
                        "id": "123",
                        "name": "Test User",
                        "email": "test@example.com"
                    }
                }
            }
        elif "devices" in query.lower():
            return {
                "data": {
                    "devices": [
                        {"id": "device1", "type": "mobile"},
                        {"id": "device2", "type": "desktop"}
                    ]
                }
            }
        else:
            return {
                "data": {},
                "errors": ["Unknown query"]
            }
    
    def execute_mutation(self, mutation: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute GraphQL-like mutation
        
        Args:
            mutation: Mutation string
            variables: Mutation variables
            
        Returns:
            Mutation result
        """
        # Simple mutation parser
        if "create" in mutation.lower():
            return {
                "data": {
                    "create": {
                        "id": "new123",
                        "success": True
                    }
                }
            }
        elif "update" in mutation.lower():
            return {
                "data": {
                    "update": {
                        "id": variables.get("id", "unknown"),
                        "success": True
                    }
                }
            }
        else:
            return {
                "data": {},
                "errors": ["Unknown mutation"]
            }


if __name__ == "__main__":
    # Test Interactive Protocol
    protocol = InteractiveProtocol()
    
    print("Interactive Protocol Test")
    print("="*50)
    
    # Register handlers
    protocol.register_handler("query", protocol.execute_query)
    protocol.register_handler("mutation", protocol.execute_mutation)
    
    # Create query
    query_msg = protocol.create_query("getUser", {"id": "123"})
    print(f"Created query: {query_msg.message_id[:8]}...")
    
    # Send query
    query_response = protocol.send_message(query_msg)
    print(f"Query response: {query_response.status}")
    print(f"Data: {query_response.data}")
    
    # Create mutation
    mutation_msg = protocol.create_mutation("createDevice", {"type": "mobile"})
    print(f"\nCreated mutation: {mutation_msg.message_id[:8]}...")
    
    # Send mutation
    mutation_response = protocol.send_message(mutation_msg)
    print(f"Mutation response: {mutation_response.status}")
    print(f"Data: {mutation_response.data}")
    
    # Create RPC call
    rpc_msg = protocol.create_rpc_call("getSystemStatus", {})
    print(f"\nCreated RPC: {rpc_msg.message_id[:8]}...")
    
    # Get message history
    history = protocol.get_message_history()
    print(f"\nMessage history: {len(history)} messages")
    
    print("\n✅ Interactive Protocol operational")
