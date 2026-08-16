import os
import json
from typing import List, Optional
from src.swarm.state import SwarmState, LLMFinding
from src.swarm.llm_util import call_llm


class LLMSecurityAnalyzer:
    def __init__(self, api_key: Optional[str] = None):
        if api_key:
            os.environ["OPENROUTER_API_KEY"] = api_key

    def _build_prompt(self, code: str, task_description: str, static_findings: List) -> str:
        static_context = ""
        if static_findings:
            static_context = "\n\nStatic analysis findings (for context, do not duplicate):\n"
            for finding in static_findings:
                # Handle both dict and object formats
                severity = finding.get('severity') if isinstance(finding, dict) else finding.severity
                description = finding.get('description') if isinstance(finding, dict) else finding.description
                location = finding.get('location') if isinstance(finding, dict) else finding.location
                static_context += f"- [{severity.upper()}] {description} at {location}\n"

        return f"""You are an expert security researcher performing adversarial code review. Your task is to find security vulnerabilities that static analysis tools might miss.

Task Description: {task_description}

Code to Analyze:
```python
{code}
```
{static_context}

Analyze the code for security vulnerabilities. Focus on:
1. Business logic flaws
2. Authentication/authorization bypasses
3. Input validation gaps
4. Insecure cryptographic practices
5. Race conditions
6. Information leakage
7. Insecure deserialization
8. Path traversal
9. Server-side request forgery (SSRF)
10. Any other security issues not caught by static analysis

Return ONLY a JSON array of findings. Each finding must have this exact structure:
[
  {{
    "vulnerability_class": "string (e.g., 'SQL Injection', 'Insecure Deserialization', 'Path Traversal')",
    "severity": "string (one of: 'low', 'medium', 'high', 'critical')",
    "description": "string (clear explanation of the vulnerability)",
    "location": "string (file:line or function name)"
  }}
]

If no vulnerabilities are found, return an empty array: []

Do not include any explanations, markdown, or text outside the JSON array."""

    def analyze(self, code: str, task_description: str, static_findings: List) -> List[LLMFinding]:
        prompt = self._build_prompt(code, task_description, static_findings)
        
        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                content = call_llm(
                    role="red_team_llm",
                    messages=[
                        {"role": "system", "content": "You are a security expert. Return only valid JSON array of findings. No other text."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=4096
                )
                
                # Try to parse JSON
                findings_data = json.loads(content)
                
                # Validate structure
                if not isinstance(findings_data, list):
                    raise ValueError("Response is not a JSON array")
                
                findings = []
                for item in findings_data:
                    if not all(k in item for k in ["vulnerability_class", "severity", "description", "location"]):
                        raise ValueError("Missing required fields in finding")
                    
                    severity = item["severity"].lower()
                    if severity not in ["low", "medium", "high", "critical"]:
                        raise ValueError(f"Invalid severity: {severity}")
                    
                    findings.append(LLMFinding(
                        vulnerability_class=item["vulnerability_class"],
                        severity=severity,
                        description=item["description"],
                        location=item["location"],
                        resolved=False
                    ))
                
                return findings
                
            except (json.JSONDecodeError, ValueError) as e:
                if attempt < max_retries:
                    print(f"LLM response parse failed (attempt {attempt + 1}): {e}. Retrying...")
                    continue
                else:
                    print(f"LLM response parse failed after {max_retries + 1} attempts: {e}")
                    return []
            except Exception as e:
                print(f"LLM API error: {e}")
                return []
        
        return []


def red_team_llm_node(state: SwarmState) -> SwarmState:
    """Run LLM-based adversarial security analysis."""
    try:
        analyzer = LLMSecurityAnalyzer()
        
        # Convert static findings to simple format for context
        static_findings = [
            {
                "severity": f.severity,
                "description": f.description,
                "location": f.location
            }
            for f in state.vulnerabilities.static_findings
        ]
        
        findings = analyzer.analyze(
            state.code.current,
            state.task.description,
            static_findings
        )
        
        state.vulnerabilities.llm_findings = findings
        
        if findings:
            state.add_log("red_team_llm", "findings_detected", f"LLM analysis found {len(findings)} vulnerabilities")
            for f in findings:
                state.add_log("red_team_llm", "finding", f"[{f.severity.upper()}] {f.vulnerability_class}: {f.description} at {f.location}")
        else:
            state.add_log("red_team_llm", "clean", "LLM analysis found no additional vulnerabilities")
            
    except Exception as e:
        state.add_log("red_team_llm", "error", f"LLM analysis failed: {str(e)}")
    
    return state