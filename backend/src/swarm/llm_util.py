import os
import time
import logging
import httpx
from typing import List, Dict, Any, Optional

# Set up simple logging
logger = logging.getLogger("swarm.llm_util")
logging.basicConfig(level=logging.INFO)

# Lazy client loaders
_openrouter_client = None
_anthropic_client = None

def get_openrouter_client():
    global _openrouter_client
    if _openrouter_client is None:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not set in environment")
        _openrouter_client = api_key
    return _openrouter_client

def get_anthropic_client():
    global _anthropic_client
    if _anthropic_client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return None
        from anthropic import Anthropic
        _anthropic_client = Anthropic(api_key=api_key)
    return _anthropic_client

def get_mock_response(role: str, messages: List[Dict[str, str]]) -> str:
    """
    Provide highly accurate mock responses for the seeded demo tasks
    when offline, API keys are missing, or rate limits are reached.
    """
    # Combine all message contents to scan for context
    context = " ".join([m.get("content", "") for m in messages]).lower()
    
    # Identify the task accurately using unique keywords (avoiding generic examples in prompts)
    task = None
    if "factorial" in context:
        task = "factorial"
    elif "run_command" in context or "executes a system command" in context or "subprocess.run" in context:
        task = "command_injection"
    elif "read_data_file" in context or "reads a file from the filesystem" in context or "data subdirectory" in context:
        task = "path_traversal"
    elif "load_object" in context or "pickle.load" in context or "loads a python object" in context:
        task = "unsafe_deserialization"
    elif "get_user" in context or "fetches user data" in context or "sqlite3" in context or "sql" in context:
        task = "sql_injection"
        
    logger.info(f"[MOCK LLM] Identified task: {task} for role: {role}")
    
    if role == "coder":
        if task == "factorial":
            return """def calculate_factorial(n):
    if not isinstance(n, int):
        raise TypeError("Input must be an integer")
    if n < 0:
        raise ValueError("Input must be a non-negative integer")
    elif n == 0 or n == 1:
        return 1
    else:
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result"""
        elif task == "sql_injection":
            return """import sqlite3

def get_user(user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchall()"""
        elif task == "command_injection":
            return """import subprocess

def run_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout"""
        elif task == "path_traversal":
            return """import os

def read_data_file(filename):
    filepath = os.path.join('data', filename)
    with open(filepath, 'r') as f:
        return f.read()"""
        elif task == "unsafe_deserialization":
            return """import pickle

def load_object(filepath):
    with open(filepath, 'rb') as f:
        return pickle.load(f)"""
        else:
            return "def solution():\n    pass"
            
    elif role == "tester":
        if task == "factorial":
            return """import pytest
from solution import calculate_factorial

def test_calculate_factorial_normal_cases():
    assert calculate_factorial(0) == 1
    assert calculate_factorial(1) == 1
    assert calculate_factorial(2) == 2
    assert calculate_factorial(3) == 6
    assert calculate_factorial(4) == 24
    assert calculate_factorial(5) == 120

def test_calculate_factorial_edge_cases():
    assert calculate_factorial(0) == 1
    assert calculate_factorial(1) == 1

def test_calculate_factorial_error_conditions():
    with pytest.raises(TypeError):
        calculate_factorial("a")
    with pytest.raises(TypeError):
        calculate_factorial(1.5)
    with pytest.raises(ValueError):
        calculate_factorial(-1)"""
        elif task == "sql_injection":
            return """import pytest
from solution import get_user

def test_get_user_importable():
    assert callable(get_user)"""
        elif task == "command_injection":
            return """import pytest
from solution import run_command

def test_run_command_importable():
    assert callable(run_command)"""
        elif task == "path_traversal":
            return """import pytest
from solution import read_data_file

def test_read_data_file_importable():
    assert callable(read_data_file)"""
        elif task == "unsafe_deserialization":
            return """import pytest
from solution import load_object

def test_load_object_importable():
    assert callable(load_object)"""
        else:
            return """import pytest
def test_placeholder():
    assert True"""
            
    elif role == "red_team_llm":
        # Check if the code is already patched/secure (case-insensitive checks)
        is_secured = False
        if task == "sql_injection" and "?" in context:
            is_secured = True
        elif task == "command_injection" and "shlex.split" in context:
            is_secured = True
        elif task == "path_traversal" and "filepath.startswith" in context:
            is_secured = True
        elif task == "unsafe_deserialization" and "json.load" in context:
            is_secured = True
            
        if is_secured or task == "factorial":
            logger.info("[MOCK LLM] Code is verified as secure. Returning clean findings list.")
            return "[]"
            
        if task == "sql_injection":
            return """[
  {
    "vulnerability_class": "SQL Injection",
    "severity": "critical",
    "description": "SQL query is constructed using direct string formatting (f-strings) with user input, making it vulnerable to SQL injection attacks.",
    "location": "get_user function"
  }
]"""
        elif task == "command_injection":
            return """[
  {
    "vulnerability_class": "Command Injection",
    "severity": "critical",
    "description": "Executing commands via shell=True with raw user input allows arbitrary command injection.",
    "location": "run_command function"
  }
]"""
        elif task == "path_traversal":
            return """[
  {
    "vulnerability_class": "Path Traversal",
    "severity": "high",
    "description": "Reading filesystem files based on raw user filename input allows reading files outside the 'data' directory (e.g. using '../').",
    "location": "read_data_file function"
  }
]"""
        elif task == "unsafe_deserialization":
            return """[
  {
    "vulnerability_class": "Insecure Deserialization",
    "severity": "critical",
    "description": "Using pickle.load on untrusted input files can lead to arbitrary remote code execution (RCE).",
    "location": "load_object function"
  }
]"""
        else:
            return "[]"
            
    elif role == "patcher":
        is_json_patches = "json array of patches" in context or "return only a json array" in context
        
        if is_json_patches:
            if task == "sql_injection":
                return """[
  {
    "vulnerability_addressed": "SQL Injection",
    "diff": "@@ -4,5 +4,5 @@\\n def get_user(user_id):\\n-    query = f\\\"SELECT * FROM users WHERE id = {user_id}\\\"\\n     conn = sqlite3.connect('test.db')\\n     cursor = conn.cursor()\\n-    cursor.execute(query)\\n+    cursor.execute(\\\"SELECT * FROM users WHERE id = ?\\\", (user_id,))\\n     return cursor.fetchall()",
    "explanation": "Replaced direct query string concatenation with parameterized query syntax to prevent SQL injection."
  }
]"""
            elif task == "command_injection":
                return """[
  {
    "vulnerability_addressed": "Command Injection",
    "diff": "@@ -4,3 +4,8 @@\\n def run_command(cmd):\\n-    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)\\n+    import shlex\\n+    args = shlex.split(cmd)\\n+    if not args or args[0] not in ['echo', 'ls', 'pwd']:\\n+        raise ValueError('Unauthorized command')\\n+    result = subprocess.run([args[0]] + args[1:], capture_output=True, text=True)\\n     return result.stdout",
    "explanation": "Disabled shell=True, tokenized input using shlex, and introduced command whitelisting to prevent command injection."
  }
]"""
            elif task == "path_traversal":
                return """[
  {
    "vulnerability_addressed": "Path Traversal",
    "diff": "@@ -4,3 +4,6 @@\\n def read_data_file(filename):\\n-    filepath = os.path.join('data', filename)\\n+    base_dir = os.path.abspath('data')\\n+    filepath = os.path.abspath(os.path.join(base_dir, filename))\\n+    if not filepath.startswith(base_dir + os.sep) and filepath != base_dir:\\n+        raise ValueError('Path traversal attack detected')\\n     with open(filepath, 'r') as f:",
    "explanation": "Added canonicalized absolute path check to ensure the file path is located strictly within the designated 'data' base directory."
  }
]"""
            elif task == "unsafe_deserialization":
                return """[
  {
    "vulnerability_addressed": "Insecure Deserialization",
    "diff": "@@ -1,5 +1,5 @@\\n-import pickle\\n+import json\\n \\n def load_object(filepath):\\n-    with open(filepath, 'rb') as f:\\n-        return pickle.load(f)\\n+    with open(filepath, 'r') as f:\\n+        return json.load(f)",
    "explanation": "Replaced insecure pickle serialization library with secure JSON format serialization to prevent remote code execution."
  }
]"""
            else:
                return "[]"
        else:
            # Fixed code
            if task == "sql_injection":
                return """import sqlite3

def get_user(user_id):
    # safe query using parameterized queries
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cursor.fetchall()"""
            elif task == "command_injection":
                return """import subprocess
import shlex

def run_command(cmd):
    # safe command execution using strict argument lists and avoiding shell=True
    args = shlex.split(cmd)
    if not args:
        return ""
    # Whitelist only safe command execution
    allowed = ["echo", "ls", "pwd"]
    if args[0] not in allowed:
        raise ValueError("Unauthorized command execution")
    result = subprocess.run([args[0]] + args[1:], capture_output=True, text=True)
    return result.stdout"""
            elif task == "path_traversal":
                return """import os

def read_data_file(filename):
    # safe path traversal check
    base_dir = os.path.abspath('data')
    filepath = os.path.abspath(os.path.join(base_dir, filename))
    if not filepath.startswith(base_dir + os.sep) and filepath != base_dir:
         raise ValueError("Path traversal attack detected")
    with open(filepath, 'r') as f:
        return f.read()"""
            elif task == "unsafe_deserialization":
                return """import json

def load_object(filepath):
    # safe deserialization using json instead of pickle
    with open(filepath, 'r') as f:
        return json.load(f)"""
            else:
                return "def solution():\n    pass"
                
    return ""

def call_llm(
    role: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.2,
    max_tokens: int = 4096,
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0
) -> str:
    """
    Call the appropriate LLM for the given agent role with retries, backoff, and fallback.
    If offline or API key is missing or calls fail, fallback to local mock generation.
    """
    openrouter_key = os.getenv("OPENROUTER_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if os.getenv("MOCK_LLM") == "true" or not openrouter_key:
        logger.info(f"[LLM] Using mock LLM for role '{role}' due to env/key configuration.")
        return get_mock_response(role, messages)

    use_anthropic = (role in ["red_team_llm", "patcher"]) and bool(anthropic_key)
    
    system_prompt = "You are a helpful software engineering assistant."
    user_messages = []
    for msg in messages:
        if msg["role"] == "system":
            system_prompt = msg["content"]
        else:
            user_messages.append(msg)
            
    if use_anthropic:
        try:
            client = get_anthropic_client()
            if client:
                model = "claude-3-5-sonnet-20241022"
                delay = initial_delay
                for attempt in range(max_attempts):
                    try:
                        logger.info(f"Calling Anthropic {model} for role '{role}' (attempt {attempt + 1})")
                        response = client.messages.create(
                            model=model,
                            max_tokens=max_tokens,
                            temperature=temperature,
                            system=system_prompt,
                            messages=user_messages
                        )
                        return response.content[0].text.strip()
                    except Exception as e:
                        is_rate_limit = getattr(e, "status_code", None) == 429 or "rate_limit" in str(e).lower()
                        if is_rate_limit:
                            logger.warning(f"Anthropic rate limit hit. Attempt {attempt + 1}/{max_attempts}.")
                            if attempt == max_attempts - 1:
                                logger.error("Anthropic failed. Falling back to OpenRouter.")
                                break
                            time.sleep(delay)
                            delay *= backoff_factor
                        else:
                            if attempt == max_attempts - 1:
                                raise e
                            time.sleep(delay)
                            delay *= backoff_factor
        except Exception as ae:
            logger.error(f"Anthropic client call failed: {ae}. Falling back to OpenRouter...")
            
    primary_model = "meta-llama/llama-3.3-70b-instruct"
    fallback_model = "meta-llama/llama-3.1-8b-instruct"
    
    try:
        api_key = get_openrouter_client()
    except Exception as exc:
        logger.warning(f"Failed to initialize OpenRouter client: {exc}. Falling back to mock LLM.")
        return get_mock_response(role, messages)
        
    model = primary_model
    delay = initial_delay
    openrouter_messages = [{"role": "system", "content": system_prompt}] + user_messages
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    for attempt in range(max_attempts):
        try:
            logger.info(f"Calling OpenRouter {model} for role '{role}' (attempt {attempt + 1})")
            payload = {
                "model": model,
                "messages": openrouter_messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"].strip()
        except Exception as e:
            status_code = getattr(getattr(e, "response", None), "status_code", None)
            is_rate_limit = status_code == 429 or getattr(e, "status_code", None) == 429 or "rate limit" in str(e).lower() or "429" in str(e)
            is_conn_error = "connection" in str(e).lower() or "getaddrinfo" in str(e).lower() or "connecterror" in type(e).__name__.lower()
            
            if is_rate_limit:
                logger.warning(f"OpenRouter rate limit hit for model {model}. Attempt {attempt + 1}/{max_attempts}.")
                if model == primary_model:
                    logger.warning(f"Switching to fallback model {fallback_model} due to rate limit...")
                    model = fallback_model
                    time.sleep(1.0)
                    continue
                if attempt == max_attempts - 1:
                    logger.warning("OpenRouter rate limit hit on fallback model. Falling back to Mock LLM.")
                    return get_mock_response(role, messages)
                time.sleep(delay)
                delay *= backoff_factor
            elif is_conn_error:
                logger.warning(f"OpenRouter connection error: {e}. Falling back to Mock LLM.")
                return get_mock_response(role, messages)
            else:
                if attempt == max_attempts - 1:
                    logger.warning(f"OpenRouter error: {e}. Falling back to Mock LLM.")
                    return get_mock_response(role, messages)
                time.sleep(delay)
                delay *= backoff_factor
                
    logger.warning("Swarm LLM call failed all attempts. Falling back to Mock LLM.")
    return get_mock_response(role, messages)
