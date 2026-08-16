from typing import Literal
from langgraph.graph import StateGraph, END

from src.swarm.state import SwarmState, Task, CodeState
from src.swarm.coder import coder_node
from src.swarm.tester import tester_node
from src.swarm.red_team_static import red_team_static_node
from src.swarm.red_team_llm import red_team_llm_node
from src.swarm.patcher import patcher_node


def should_continue_after_tester(state: SwarmState) -> Literal["coder", "red_team_static", "flagged_for_human_review"]:
    """After Tester: if tests fail -> Coder (retry), if pass -> Red-Team Static"""
    if state.iteration >= state.max_iterations:
        return "flagged_for_human_review"
    
    if state.test and state.test.passed:
        return "red_team_static"
    
    # Test failed - increment iteration and go back to coder
    return "increment_iteration"


def should_continue_after_red_team_static(state: SwarmState) -> Literal["red_team_llm"]:
    """After Red-Team Static: always go to LLM layer"""
    return "red_team_llm"


def should_continue_after_red_team_llm(state: SwarmState) -> Literal["patcher", "done"]:
    """After LLM Red-Team: if any findings -> Patcher, if clean -> done"""
    has_findings = (
        bool(state.vulnerabilities.static_findings) or 
        bool(state.vulnerabilities.llm_findings)
    )
    if has_findings:
        return "patcher"
    return "done"


def should_continue_after_patcher(state: SwarmState) -> Literal["tester", "flagged_for_human_review"]:
    """After Patcher: always go to Tester for re-verification (strict edge order)"""
    if state.iteration >= state.max_iterations:
        return "flagged_for_human_review"
    return "tester"


def increment_iteration_node(state: SwarmState) -> SwarmState:
    state.iteration += 1
    state.add_log("orchestrator", "test_failed_retry", f"Tests failed, incrementing iteration to {state.iteration}")
    return state


def build_phase4_graph() -> StateGraph:
    graph = StateGraph(SwarmState)
    
    # Add nodes
    graph.add_node("coder", coder_node)
    graph.add_node("tester", tester_node)
    graph.add_node("increment_iteration", increment_iteration_node)
    graph.add_node("red_team_static", red_team_static_node)
    graph.add_node("red_team_llm", red_team_llm_node)
    graph.add_node("patcher", patcher_node)
    
    # Add edges
    graph.set_entry_point("coder")
    graph.add_edge("coder", "tester")
    
    # Conditional edge from tester
    graph.add_conditional_edges(
        "tester",
        should_continue_after_tester,
        {
            "increment_iteration": "increment_iteration",
            "red_team_static": "red_team_static",
            "flagged_for_human_review": END
        }
    )
    
    graph.add_edge("increment_iteration", "coder")
    
    # Static -> LLM (always)
    graph.add_edge("red_team_static", "red_team_llm")
    
    # LLM -> Patcher (if findings) or Done (if clean)
    graph.add_conditional_edges(
        "red_team_llm",
        should_continue_after_red_team_llm,
        {
            "patcher": "patcher",
            "done": END
        }
    )
    
    # Patcher -> Tester (strict edge order: always re-verify before re-running Red-Team)
    graph.add_conditional_edges(
        "patcher",
        should_continue_after_patcher,
        {
            "tester": "tester",
            "flagged_for_human_review": END
        }
    )
    
    return graph.compile()


def run_phase4(task_description: str, language: str = "python", max_iterations: int = 5, on_step_callback = None) -> SwarmState:
    initial_state = SwarmState(
        task=Task(description=task_description, language=language),
        code=CodeState(current=""),
        max_iterations=max_iterations
    )
    
    graph = build_phase4_graph()
    
    final_state = initial_state
    if on_step_callback:
        # Trigger initial callback
        on_step_callback(initial_state)
        
        for event in graph.stream(initial_state.model_dump()):
            for node_name, state_dict in event.items():
                current_state = SwarmState(**state_dict)
                final_state = current_state
                on_step_callback(current_state)
    else:
        final_state_dict = graph.invoke(initial_state.model_dump())
        final_state = SwarmState(**final_state_dict)
    
    # Set final status based on results
    if final_state.test and final_state.test.passed:
        has_findings = (
            bool(final_state.vulnerabilities.static_findings) or 
            bool(final_state.vulnerabilities.llm_findings)
        )
        if has_findings:
            final_state.status = "flagged_for_human_review"
            static_count = len(final_state.vulnerabilities.static_findings)
            llm_count = len(final_state.vulnerabilities.llm_findings)
            final_state.add_log("orchestrator", "findings_detected", f"Static: {static_count}, LLM: {llm_count} vulnerabilities found")
        else:
            final_state.status = "done"
            final_state.add_log("orchestrator", "phase4_complete", "All tests passed, no vulnerabilities found")
    elif final_state.iteration >= final_state.max_iterations:
        final_state.status = "flagged_for_human_review"
        final_state.add_log("orchestrator", "max_iterations_exceeded", f"Reached max_iterations ({final_state.max_iterations})")
    
    if on_step_callback:
        # Call it one final time to broadcast the updated terminal status
        on_step_callback(final_state)
        
    return final_state