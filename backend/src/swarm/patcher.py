import os
import json
from typing import List, Optional
from src.swarm.state import SwarmState, PatchEntry
from src.swarm.llm_util import call_llm


class PatcherAgent:
    def __init__(self, api_key: Optional[str] = None):
        if api_key:
            os.environ["OPENROUTER_API_KEY"] = api_key

    def _build_prompt(self, code: str, static_findings: List, llm_findings: List) -> str:
        findings_text = ""
        
        if static_findings:
            findings_text += "Static Analysis Findings:\n"
            for f in static_findings:
                if not f.resolved:
                    findings_text += f"- [{f.severity.upper()}] {f.tool}: {f.description} at {f.location}\n"
        
        if llm_findings:
            findings_text += "\nLLM Security Findings:\n"
            for f in llm_findings:
                if not f.resolved:
                    findings_text += f"- [{f.severity.upper()}] {f.vulnerability_class}: {f.description} at {f.location}\n"
        
        if not findings_text:
            findings_text = "No outstanding vulnerabilities to fix."
        
        return f"""You are a security expert tasked with fixing vulnerabilities in code. You will receive the current code and a list of outstanding vulnerabilities.

Current Code:
```python
{code}
```

Outstanding Vulnerabilities to Fix:
{findings_text}

Your task is to produce the COMPLETE FIXED CODE that addresses ALL the vulnerabilities listed above.

Requirements:
- Return ONLY the fixed Python code, no markdown, no explanations
- The code must be complete and runnable
- Fix all vulnerabilities while preserving the original functionality
- Do not introduce new vulnerabilities

Return ONLY the fixed Python code."""

    def generate_fixed_code(self, code: str, static_findings: List, llm_findings: List) -> str:
        prompt = self._build_prompt(code, static_findings, llm_findings)
        
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                content = call_llm(
                    role="patcher",
                    messages=[
                        {"role": "system", "content": "You are a security expert. Write clean, secure code only."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=4096
                )
                
                # Strip markdown code fences if present
                if content.startswith("```"):
                    lines = content.split("\n")
                    if lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines and lines[-1].startswith("```"):
                        lines = lines[:-1]
                    content = "\n".join(lines)
                
                return content
                
            except Exception as e:
                if attempt < max_retries:
                    print(f"Patcher API error (attempt {attempt + 1}): {e}. Retrying...")
                    continue
                else:
                    print(f"Patcher API error after {max_retries + 1} attempts: {e}")
                    return code  # Return original code on failure
        
        return code

    def _build_patch_prompt(self, code: str, static_findings: List, llm_findings: List) -> str:
        findings_text = ""
        
        if static_findings:
            findings_text += "Static Analysis Findings:\n"
            for f in static_findings:
                if not f.resolved:
                    findings_text += f"- [{f.severity.upper()}] {f.tool}: {f.description} at {f.location}\n"
        
        if llm_findings:
            findings_text += "\nLLM Security Findings:\n"
            for f in llm_findings:
                if not f.resolved:
                    findings_text += f"- [{f.severity.upper()}] {f.vulnerability_class}: {f.description} at {f.location}\n"
        
        return f"""You are a security expert. For EACH vulnerability, provide a unified diff and explanation.

Current Code:
```python
{code}
```

Outstanding Vulnerabilities:
{findings_text}

Return ONLY a JSON array of patches:
[
  {{
    "vulnerability_addressed": "string",
    "diff": "string (unified diff format)",
    "explanation": "string"
  }}
]"""

    def generate_patches(self, code: str, static_findings: List, llm_findings: List) -> List[PatchEntry]:
        prompt = self._build_patch_prompt(code, static_findings, llm_findings)
        
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                content = call_llm(
                    role="patcher",
                    messages=[
                        {"role": "system", "content": "You are a security expert. Return only valid JSON array of patches. No other text."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=4096
                )
                
                # Try to parse JSON
                patches_data = json.loads(content)
                
                # Validate structure
                if not isinstance(patches_data, list):
                    raise ValueError("Response is not a JSON array")
                
                patches = []
                for item in patches_data:
                    if not all(k in item for k in ["vulnerability_addressed", "diff", "explanation"]):
                        raise ValueError("Missing required fields in patch")
                    
                    patches.append(PatchEntry(
                        vulnerability_addressed=item["vulnerability_addressed"],
                        diff=item["diff"],
                        explanation=item["explanation"]
                    ))
                
                return patches
                
            except (json.JSONDecodeError, ValueError) as e:
                if attempt < max_retries:
                    print(f"Patcher response parse failed (attempt {attempt + 1}): {e}. Retrying...")
                    continue
                else:
                    print(f"Patcher response parse failed after {max_retries + 1} attempts: {e}")
                    return []
            except Exception as e:
                print(f"Patcher API error: {e}")
                return []
        
        return []


def patcher_node(state: SwarmState) -> SwarmState:
    """Generate fixed code and patches for outstanding vulnerabilities."""
    try:
        agent = PatcherAgent()
        
        # Get only outstanding (unresolved) findings
        outstanding_static = [f for f in state.vulnerabilities.static_findings if not f.resolved]
        outstanding_llm = [f for f in state.vulnerabilities.llm_findings if not f.resolved]
        
        if not outstanding_static and not outstanding_llm:
            state.add_log("patcher", "no_work", "No outstanding vulnerabilities to patch")
            return state
        
        # Generate fixed code
        fixed_code = agent.generate_fixed_code(
            state.code.current,
            outstanding_static,
            outstanding_llm
        )
        
        # Generate patches for history
        patches = agent.generate_patches(
            state.code.current,
            outstanding_static,
            outstanding_llm
        )
        
        if fixed_code != state.code.current:
            # Store previous code in history
            state.code.history.append(state.code.current)
            
            # Apply the fixed code
            state.code.current = fixed_code
            
            # Clear test results so Tester re-runs on new code
            state.test = None
            
            state.add_log("patcher", "code_fixed", f"Applied fixes for {len(outstanding_static) + len(outstanding_llm)} vulnerabilities")
            
            if patches:
                for patch in patches:
                    state.patch_history.append(patch)
                    state.add_log("patcher", "patch", f"[{patch.vulnerability_addressed}] {patch.explanation}")
            
            # Note: vulnerabilities are NOT marked resolved here - they will be 
            # re-verified by Tester and Red-Team in the next loop iteration
        else:
            state.add_log("patcher", "no_changes", "No code changes generated")
             
    except Exception as e:
        state.add_log("patcher", "error", f"Patcher failed: {str(e)}")
    
    return state