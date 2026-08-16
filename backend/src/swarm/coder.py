import os
from typing import Optional

from src.swarm.state import SwarmState


from src.swarm.llm_util import call_llm

class CoderAgent:
    def __init__(self, api_key: Optional[str] = None):
        if api_key:
            os.environ["OPENROUTER_API_KEY"] = api_key

    def _build_prompt(self, state: SwarmState, is_retry: bool) -> str:
        base_prompt = f"""You are a Coder agent. Write clean, functional code for the following task.

Task: {state.task.description}
Language: {state.task.language}

Requirements:
- Write only the code, no markdown formatting, no explanations
- The code must be complete and runnable
- Handle edge cases appropriately
"""

        if is_retry and state.test and state.test.failures:
            base_prompt += f"\nPrevious test failures:\n"
            for failure in state.test.failures:
                base_prompt += f"- {failure}\n"

        if is_retry and state.patch_history:
            base_prompt += "\nPrevious patches applied (for context):\n"
            for patch in state.patch_history:
                base_prompt += f"- {patch.vulnerability_addressed}: {patch.explanation}\n"

        return base_prompt

    def generate_code(self, state: SwarmState) -> str:
        is_retry = state.iteration > 0
        prompt = self._build_prompt(state, is_retry)

        code = call_llm(
            role="coder",
            messages=[
                {"role": "system", "content": "You are an expert software engineer. Write clean, correct code only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=4096
        )

        # Strip markdown code fences if present
        if code.startswith("```"):
            lines = code.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            code = "\n".join(lines)
        return code


def coder_node(state: SwarmState) -> SwarmState:
    agent = CoderAgent()
    
    # Store previous code in history
    if state.code.current:
        state.code.history.append(state.code.current)
    
    # Generate new code
    new_code = agent.generate_code(state)
    state.code.current = new_code
    
    state.add_log("coder", "generated_code", f"Iteration {state.iteration}: Generated {len(new_code)} chars of {state.task.language} code")
    
    return state