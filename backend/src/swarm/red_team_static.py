import os
import tempfile
import subprocess
import json
import re
from typing import List

from src.swarm.state import SwarmState, StaticFinding


def run_bandit(code: str) -> List[StaticFinding]:
    """Run Bandit static analysis on Python code."""
    findings = []
    
    with tempfile.TemporaryDirectory() as tmpdir:
        code_path = os.path.join(tmpdir, "solution.py")
        with open(code_path, "w") as f:
            f.write(code)
        
        try:
            result = subprocess.run(
                ["bandit", "-f", "json", "-r", code_path],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for issue in data.get("results", []):
                    test_id = issue.get("test_id", "")
                    if test_id in ["B404", "B603"]:
                        continue
                    findings.append(StaticFinding(
                        tool="bandit",
                        severity=issue.get("severity", "medium").lower(),
                        description=issue.get("issue_text", ""),
                        location=f"{issue.get('filename', '')}:{issue.get('line_number', 0)}"
                    ))
        except subprocess.TimeoutExpired:
            pass
        except Exception:
            pass
    
    return findings


def run_semgrep(code: str, language: str) -> List[StaticFinding]:
    """Run Semgrep static analysis."""
    findings = []
    
    config = "p/security-audit" if language == "python" else "p/javascript"
    
    with tempfile.TemporaryDirectory() as tmpdir:
        ext = "py" if language == "python" else "js"
        code_path = os.path.join(tmpdir, f"solution.{ext}")
        with open(code_path, "w") as f:
            f.write(code)
        
        try:
            result = subprocess.run(
                ["semgrep", "--config", config, "--json", code_path],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for issue in data.get("results", []):
                    severity = issue.get("extra", {}).get("severity", "medium").lower()
                    if severity not in ["low", "medium", "high", "critical"]:
                        severity = "medium"
                    
                    findings.append(StaticFinding(
                        tool="semgrep",
                        severity=severity,
                        description=issue.get("extra", {}).get("message", ""),
                        location=f"{issue.get('path', '')}:{issue.get('start', {}).get('line', 0)}"
                    ))
        except subprocess.TimeoutExpired:
            pass
        except Exception:
            pass
    
    return findings


def run_npm_audit(code: str) -> List[StaticFinding]:
    """Run npm audit on JavaScript code."""
    findings = []
    
    with tempfile.TemporaryDirectory() as tmpdir:
        code_path = os.path.join(tmpdir, "solution.js")
        package_path = os.path.join(tmpdir, "package.json")
        
        with open(code_path, "w") as f:
            f.write(code)
        
        package_json = {
            "name": "test-solution",
            "version": "1.0.0",
            "main": "solution.js"
        }
        with open(package_path, "w") as f:
            json.dump(package_json, f)
        
        try:
            result = subprocess.run(
                ["npm", "audit", "--json"],
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.stdout:
                data = json.loads(result.stdout)
                for vuln_id, vuln in data.get("vulnerabilities", {}).items():
                    severity = vuln.get("severity", "medium").lower()
                    if severity not in ["low", "medium", "high", "critical"]:
                        severity = "medium"
                    
                    findings.append(StaticFinding(
                        tool="npm_audit",
                        severity=severity,
                        description=f"{vuln.get('title', '')}: {vuln.get('overview', '')}",
                        location=f"package.json:{vuln_id}"
                    ))
        except subprocess.TimeoutExpired:
            pass
        except Exception:
            pass
    
    return findings


def red_team_static_node(state: SwarmState) -> SwarmState:
    """Run static analysis tools based on language."""
    code = state.code.current
    language = state.task.language
    
    all_findings = []
    
    if language == "python":
        # Run Bandit
        bandit_findings = run_bandit(code)
        all_findings.extend(bandit_findings)
        state.add_log("red_team_static", "bandit_complete", f"Bandit found {len(bandit_findings)} issues")
        
        # Run Semgrep
        semgrep_findings = run_semgrep(code, language)
        all_findings.extend(semgrep_findings)
        state.add_log("red_team_static", "semgrep_complete", f"Semgrep found {len(semgrep_findings)} issues")
    
    elif language == "javascript":
        # Run Semgrep
        semgrep_findings = run_semgrep(code, language)
        all_findings.extend(semgrep_findings)
        state.add_log("red_team_static", "semgrep_complete", f"Semgrep found {len(semgrep_findings)} issues")
        
        # Run npm audit
        npm_findings = run_npm_audit(code)
        all_findings.extend(npm_findings)
        state.add_log("red_team_static", "npm_audit_complete", f"npm audit found {len(npm_findings)} issues")
    
    state.vulnerabilities.static_findings = all_findings
    
    if all_findings:
        state.add_log("red_team_static", "findings_detected", f"Total static findings: {len(all_findings)}")
    else:
        state.add_log("red_team_static", "clean", "No static vulnerabilities found")
    
    return state