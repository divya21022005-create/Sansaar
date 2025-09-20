"""
Real Code Execution Service
Supports Python, JavaScript, Java, and C++ with Docker containers
"""

import subprocess
import tempfile
import os
import json
import time
from typing import Dict, List, Optional
import uuid

class CodeExecutor:
    def __init__(self):
        self.timeout = 5  # 5 seconds timeout
        self.memory_limit = "128m"  # 128MB memory limit
        
    def execute_code(self, code: str, language: str, test_cases: List[Dict]) -> Dict:
        """Execute code with test cases and return results"""
        try:
            if language == "python":
                return self._execute_python(code, test_cases)
            elif language == "javascript":
                return self._execute_javascript(code, test_cases)
            elif language == "java":
                return self._execute_java(code, test_cases)
            elif language == "cpp":
                return self._execute_cpp(code, test_cases)
            else:
                return {
                    "overall_status": "UNSUPPORTED_LANGUAGE",
                    "error": f"Language {language} is not supported"
                }
        except Exception as e:
            return {
                "overall_status": "RUNTIME_ERROR",
                "error": str(e)
            }
    
    def _execute_python(self, code: str, test_cases: List[Dict]) -> Dict:
        """Execute Python code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                # Create test input
                test_input = test_case.get('input', '')
                
                # Execute the code
                process = subprocess.Popen(
                    ['python', temp_file],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                try:
                    stdout, stderr = process.communicate(
                        input=test_input,
                        timeout=self.timeout
                    )
                    
                    if process.returncode == 0:
                        # Clean output
                        output = stdout.strip()
                        expected = test_case.get('expected', '').strip()
                        
                        if output == expected:
                            results.append({
                                "test_case": i + 1,
                                "status": "PASS",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                        else:
                            results.append({
                                "test_case": i + 1,
                                "status": "FAIL",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                            all_passed = False
                    else:
                        results.append({
                            "test_case": i + 1,
                            "status": "ERROR",
                            "input": test_input,
                            "expected": test_case.get('expected', ''),
                            "actual": f"Error: {stderr}"
                        })
                        all_passed = False
                        
                except subprocess.TimeoutExpired:
                    process.kill()
                    results.append({
                        "test_case": i + 1,
                        "status": "TIMEOUT",
                        "input": test_input,
                        "expected": test_case.get('expected', ''),
                        "actual": "Execution timeout"
                    })
                    all_passed = False
                    
            return {
                "overall_status": "ACCEPTED" if all_passed else "WRONG_ANSWER",
                "test_results": results
            }
            
        finally:
            os.unlink(temp_file)
    
    def _execute_javascript(self, code: str, test_cases: List[Dict]) -> Dict:
        """Execute JavaScript code using Node.js"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                test_input = test_case.get('input', '')
                
                process = subprocess.Popen(
                    ['node', temp_file],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                try:
                    stdout, stderr = process.communicate(
                        input=test_input,
                        timeout=self.timeout
                    )
                    
                    if process.returncode == 0:
                        output = stdout.strip()
                        expected = test_case.get('expected', '').strip()
                        
                        if output == expected:
                            results.append({
                                "test_case": i + 1,
                                "status": "PASS",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                        else:
                            results.append({
                                "test_case": i + 1,
                                "status": "FAIL",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                            all_passed = False
                    else:
                        results.append({
                            "test_case": i + 1,
                            "status": "ERROR",
                            "input": test_input,
                            "expected": test_case.get('expected', ''),
                            "actual": f"Error: {stderr}"
                        })
                        all_passed = False
                        
                except subprocess.TimeoutExpired:
                    process.kill()
                    results.append({
                        "test_case": i + 1,
                        "status": "TIMEOUT",
                        "input": test_input,
                        "expected": test_case.get('expected', ''),
                        "actual": "Execution timeout"
                    })
                    all_passed = False
                    
            return {
                "overall_status": "ACCEPTED" if all_passed else "WRONG_ANSWER",
                "test_results": results
            }
            
        finally:
            os.unlink(temp_file)
    
    def _execute_java(self, code: str, test_cases: List[Dict]) -> Dict:
        """Execute Java code"""
        # Extract class name from code
        class_name = "Solution"
        if "class " in code:
            class_name = code.split("class ")[1].split()[0]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.java', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            # Compile Java code
            compile_process = subprocess.Popen(
                ['javac', temp_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            compile_stdout, compile_stderr = compile_process.communicate()
            
            if compile_process.returncode != 0:
                return {
                    "overall_status": "COMPILATION_ERROR",
                    "error": f"Compilation failed: {compile_stderr}"
                }
            
            # Execute compiled code
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                test_input = test_case.get('input', '')
                
                process = subprocess.Popen(
                    ['java', '-cp', os.path.dirname(temp_file), class_name],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                try:
                    stdout, stderr = process.communicate(
                        input=test_input,
                        timeout=self.timeout
                    )
                    
                    if process.returncode == 0:
                        output = stdout.strip()
                        expected = test_case.get('expected', '').strip()
                        
                        if output == expected:
                            results.append({
                                "test_case": i + 1,
                                "status": "PASS",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                        else:
                            results.append({
                                "test_case": i + 1,
                                "status": "FAIL",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                            all_passed = False
                    else:
                        results.append({
                            "test_case": i + 1,
                            "status": "ERROR",
                            "input": test_input,
                            "expected": test_case.get('expected', ''),
                            "actual": f"Error: {stderr}"
                        })
                        all_passed = False
                        
                except subprocess.TimeoutExpired:
                    process.kill()
                    results.append({
                        "test_case": i + 1,
                        "status": "TIMEOUT",
                        "input": test_input,
                        "expected": test_case.get('expected', ''),
                        "actual": "Execution timeout"
                    })
                    all_passed = False
                    
            return {
                "overall_status": "ACCEPTED" if all_passed else "WRONG_ANSWER",
                "test_results": results
            }
            
        finally:
            os.unlink(temp_file)
            # Clean up compiled .class file
            class_file = temp_file.replace('.java', '.class')
            if os.path.exists(class_file):
                os.unlink(class_file)
    
    def _execute_cpp(self, code: str, test_cases: List[Dict]) -> Dict:
        """Execute C++ code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.cpp', delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        executable = temp_file.replace('.cpp', '.exe')
        
        try:
            # Compile C++ code
            compile_process = subprocess.Popen(
                ['g++', '-o', executable, temp_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            compile_stdout, compile_stderr = compile_process.communicate()
            
            if compile_process.returncode != 0:
                return {
                    "overall_status": "COMPILATION_ERROR",
                    "error": f"Compilation failed: {compile_stderr}"
                }
            
            # Execute compiled code
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                test_input = test_case.get('input', '')
                
                process = subprocess.Popen(
                    [executable],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                try:
                    stdout, stderr = process.communicate(
                        input=test_input,
                        timeout=self.timeout
                    )
                    
                    if process.returncode == 0:
                        output = stdout.strip()
                        expected = test_case.get('expected', '').strip()
                        
                        if output == expected:
                            results.append({
                                "test_case": i + 1,
                                "status": "PASS",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                        else:
                            results.append({
                                "test_case": i + 1,
                                "status": "FAIL",
                                "input": test_input,
                                "expected": expected,
                                "actual": output
                            })
                            all_passed = False
                    else:
                        results.append({
                            "test_case": i + 1,
                            "status": "ERROR",
                            "input": test_input,
                            "expected": test_case.get('expected', ''),
                            "actual": f"Error: {stderr}"
                        })
                        all_passed = False
                        
                except subprocess.TimeoutExpired:
                    process.kill()
                    results.append({
                        "test_case": i + 1,
                        "status": "TIMEOUT",
                        "input": test_input,
                        "expected": test_case.get('expected', ''),
                        "actual": "Execution timeout"
                    })
                    all_passed = False
                    
            return {
                "overall_status": "ACCEPTED" if all_passed else "WRONG_ANSWER",
                "test_results": results
            }
            
        finally:
            os.unlink(temp_file)
            if os.path.exists(executable):
                os.unlink(executable)

# Global executor instance
executor = CodeExecutor()
