import os
import tempfile
import subprocess
import json
from typing import Optional
from src.swarm.state import SwarmState, TestResults
from src.swarm.llm_util import call_llm


class TesterAgent:
    def __init__(self, api_key: Optional[str] = None):
        if api_key:
            os.environ["OPENROUTER_API_KEY"] = api_key

    def _build_prompt(self, task_description: str, code: str, language: str) -> str:
        if language == "python":
            return f"""You are a Tester agent. Write comprehensive pytest tests for the following code.

Task: {task_description}

Code to test:
```python
{code}
```

Requirements:
- Write only the test file content, no markdown, no explanations
- Use pytest framework
- Test normal cases, edge cases, and error conditions
- Import the code under test appropriately (assume it's in a module named 'solution')
- Tests should be self-contained and runnable with 'pytest -v'
- Do NOT use any external dependencies beyond standard library and pytest

Return ONLY the Python test code."""
        else:
            return f"""You are a Tester agent. Write comprehensive tests for the following JavaScript code.

Task: {task_description}

Code to test:
```javascript
{code}
```

Requirements:
- Write only the test file content, no markdown, no explanations
- Use Jest framework
- Test normal cases, edge cases, and error conditions
- Tests should be self-contained and runnable with 'npm test'
- Do NOT use any external dependencies beyond standard library and Jest

Return ONLY the JavaScript test code."""

    def generate_tests(self, task_description: str, code: str, language: str) -> str:
        prompt = self._build_prompt(task_description, code, language)

        test_code = call_llm(
            role="tester",
            messages=[
                {"role": "system", "content": "You are an expert test engineer. Write comprehensive, correct tests only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=4096
        )

        # Strip markdown code fences if present
        if test_code.startswith("```"):
            lines = test_code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            test_code = "\n".join(lines)
        return test_code

    def _run_python_tests(self, code: str, test_code: str, timeout: int = 30) -> TestResults:
        with tempfile.TemporaryDirectory() as tmpdir:
            solution_path = os.path.join(tmpdir, "solution.py")
            test_path = os.path.join(tmpdir, "test_solution.py")
            
            with open(solution_path, "w") as f:
                f.write(code)
            with open(test_path, "w") as f:
                f.write(test_code)
            
            # Run pytest with resource limits
            try:
                result = subprocess.run(
                    ["python", "-m", "pytest", "test_solution.py", "-v", "--tb=short", "--no-header"],
                    cwd=tmpdir,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                
                passed = result.returncode == 0
                failures = []
                if not passed:
                    # Parse failures from output
                    for line in result.stdout.split("\n"):
                        if "FAILED" in line or "ERROR" in line:
                            failures.append(line.strip())
                    if not failures and result.stderr:
                        failures.append(result.stderr.strip())
                
                return TestResults(
                    passed=passed,
                    failures=failures,
                    output=result.stdout + result.stderr
                )
            except subprocess.TimeoutExpired:
                return TestResults(
                    passed=False,
                    failures=[f"Test execution timed out after {timeout} seconds"],
                    output=""
                )
            except Exception as e:
                return TestResults(
                    passed=False,
                    failures=[f"Test execution error: {str(e)}"],
                    output=""
                )

    def _run_javascript_tests(self, code: str, test_code: str, timeout: int = 30) -> TestResults:
        with tempfile.TemporaryDirectory() as tmpdir:
            solution_path = os.path.join(tmpdir, "solution.js")
            test_path = os.path.join(tmpdir, "solution.test.js")
            package_path = os.path.join(tmpdir, "package.json")
            
            with open(solution_path, "w") as f:
                f.write(code)
            with open(test_path, "w") as f:
                f.write(test_code)
            
            # Create minimal package.json
            package_json = {
                "name": "test-solution",
                "version": "1.0.0",
                "scripts": {"test": "jest --verbose"},
                "devDependencies": {"jest": "^29.7.0"}
            }
            with open(package_path, "w") as f:
                json.dump(package_json, f)
            
            try:
                # Install dependencies
                install_result = subprocess.run(
                    ["npm", "install", "--prefix", tmpdir],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if install_result.returncode != 0:
                    return TestResults(
                        passed=False,
                        failures=[f"npm install failed: {install_result.stderr}"],
                        output=install_result.stdout + install_result.stderr
                    )
                
                # Run tests
                result = subprocess.run(
                    ["npm", "test", "--prefix", tmpdir],
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                
                passed = result.returncode == 0
                failures = []
                if not passed:
                    for line in result.stdout.split("\n"):
                        if "FAIL" in line or "Error" in line:
                            failures.append(line.strip())
                    if not failures and result.stderr:
                        failures.append(result.stderr.strip())
                
                return TestResults(
                    passed=passed,
                    failures=failures,
                    output=result.stdout + result.stderr
                )
            except subprocess.TimeoutExpired:
                return TestResults(
                    passed=False,
                    failures=[f"Test execution timed out after {timeout} seconds"],
                    output=""
                )
            except Exception as e:
                return TestResults(
                    passed=False,
                    failures=[f"Test execution error: {str(e)}"],
                    output=""
                )

    def run_tests(self, state: SwarmState) -> TestResults:
        if not state.test_code:
            state.test_code = self.generate_tests(state.task.description, state.code.current, state.task.language)
            state.add_log("tester", "generated_tests", "Generated initial test suite for this run")
        
        if state.task.language == "python":
            return self._run_python_tests(state.code.current, state.test_code)
        else:
            return self._run_javascript_tests(state.code.current, state.test_code)


def tester_node(state: SwarmState) -> SwarmState:
    agent = TesterAgent()
    
    test_results = agent.run_tests(state)
    state.test = test_results
    
    if test_results.passed:
        state.add_log("tester", "tests_passed", f"Iteration {state.iteration}: All tests passed")
    else:
        state.add_log("tester", "tests_failed", f"Iteration {state.iteration}: {len(test_results.failures)} test(s) failed")
    
    return state