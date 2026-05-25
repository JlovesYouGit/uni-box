#!/usr/bin/env python3
"""
Auto Executor - Automatic execution system for engram-proto
Executes code automatically without terminal commands
"""

import os
import sys
import importlib.util
import threading
import time
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ExecutionResult:
    """Result of automatic execution"""
    success: bool
    output: Any
    error: Optional[str]
    execution_time: float


class AutoExecutor:
    """
    Automatic execution system for engram-proto
    
    Key Features:
    - Automatic code execution
    - No terminal commands required
    - Background execution
    - Error handling
    - Result tracking
    """
    
    def __init__(self):
        self.execution_history: Dict[str, ExecutionResult] = {}
        self.running_tasks: Dict[str, threading.Thread] = {}
        
    def execute_python_file(self, file_path: str) -> ExecutionResult:
        """
        Execute Python file automatically
        
        Args:
            file_path: Path to Python file
            
        Returns:
            ExecutionResult
        """
        start_time = time.time()
        
        try:
            # Load module from file
            spec = importlib.util.spec_from_file_location("module", file_path)
            if spec is None or spec.loader is None:
                return ExecutionResult(
                    success=False,
                    output=None,
                    error="Could not load module",
                    execution_time=time.time() - start_time
                )
            
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Execute main if exists
            if hasattr(module, 'main'):
                result = module.main()
                output = result
            else:
                output = "Module loaded successfully"
            
            execution_time = time.time() - start_time
            
            result = ExecutionResult(
                success=True,
                output=output,
                error=None,
                execution_time=execution_time
            )
            
            self.execution_history[file_path] = result
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            result = ExecutionResult(
                success=False,
                output=None,
                error=str(e),
                execution_time=execution_time
            )
            
            self.execution_history[file_path] = result
            return result
    
    def execute_function(self, func: Callable, *args, **kwargs) -> ExecutionResult:
        """
        Execute function automatically
        
        Args:
            func: Function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            ExecutionResult
        """
        start_time = time.time()
        
        try:
            output = func(*args, **kwargs)
            execution_time = time.time() - start_time
            
            result = ExecutionResult(
                success=True,
                output=output,
                error=None,
                execution_time=execution_time
            )
            
            func_name = getattr(func, '__name__', str(func))
            self.execution_history[func_name] = result
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            result = ExecutionResult(
                success=False,
                output=None,
                error=str(e),
                execution_time=execution_time
            )
            
            func_name = getattr(func, '__name__', str(func))
            self.execution_history[func_name] = result
            return result
    
    def execute_background(self, func: Callable, task_id: str, *args, **kwargs) -> None:
        """
        Execute function in background
        
        Args:
            func: Function to execute
            task_id: Task identifier
            *args: Function arguments
            **kwargs: Function keyword arguments
        """
        def background_task():
            result = self.execute_function(func, *args, **kwargs)
            # Store result
            self.execution_history[task_id] = result
            # Remove from running tasks
            if task_id in self.running_tasks:
                del self.running_tasks[task_id]
        
        thread = threading.Thread(target=background_task)
        self.running_tasks[task_id] = thread
        thread.start()
    
    def get_execution_status(self, task_id: str) -> Dict[str, Any]:
        """
        Get execution status of task
        
        Args:
            task_id: Task identifier
            
        Returns:
            Status dictionary
        """
        if task_id in self.running_tasks:
            return {
                'status': 'running',
                'task_id': task_id
            }
        elif task_id in self.execution_history:
            result = self.execution_history[task_id]
            return {
                'status': 'completed',
                'success': result.success,
                'execution_time': result.execution_time,
                'error': result.error
            }
        else:
            return {
                'status': 'not_found'
            }
    
    def wait_for_completion(self, task_id: str, timeout: float = 30.0) -> bool:
        """
        Wait for task completion
        
        Args:
            task_id: Task identifier
            timeout: Maximum wait time in seconds
            
        Returns:
            True if task completed
        """
        if task_id not in self.running_tasks:
            return task_id in self.execution_history
        
        thread = self.running_tasks[task_id]
        thread.join(timeout=timeout)
        
        return task_id in self.execution_history
    
    def get_all_results(self) -> Dict[str, ExecutionResult]:
        """
        Get all execution results
        
        Returns:
            Dictionary of all results
        """
        return self.execution_history.copy()
    
    def clear_history(self) -> None:
        """Clear execution history"""
        self.execution_history.clear()
    
    def auto_run_system(self) -> None:
        """
        Automatically run the engram-proto system
        Executes all components in sequence
        """
        print("Auto-executing engram-proto system...")
        
        # Import and run components
        components = [
            'qr_compressor',
            'qr_vector_generator',
            'verify_qr_vector',
            'qr_pattern_generator',
            'data_access',
            'simple_merge',
            'verify_hash',
            'create_qr_from_png',
            'merge_vectors_to_png',
            'analyze_engraved_pattern',
            'simple_qr_creator',
            'final_merge',
            'verify_3d_compression',
            'os_layer_interface'
        ]
        
        results = {}
        
        for component in components:
            file_path = f"{component}.py"
            if Path(file_path).exists():
                result = self.execute_python_file(file_path)
                results[component] = result
                print(f"  {component}: {'✓' if result.success else '✗'}")
        
        print(f"\nAuto-execution complete: {sum(1 for r in results.values() if r.success)}/{len(results)} components executed successfully")
        
        return results


if __name__ == "__main__":
    # Test Auto Executor
    executor = AutoExecutor()
    
    # Test function execution
    def test_function(x, y):
        return x + y
    
    result = executor.execute_function(test_function, 5, 3)
    print(f"Function execution result: {result}")
    
    # Test background execution
    def background_task():
        time.sleep(1)
        return "Background task complete"
    
    executor.execute_background(background_task, "task1")
    status = executor.get_execution_status("task1")
    print(f"Background task status: {status}")
    
    # Wait for completion
    executor.wait_for_completion("task1")
    final_status = executor.get_execution_status("task1")
    print(f"Final status: {final_status}")
    
    print("\n✅ Auto Executor operational")
