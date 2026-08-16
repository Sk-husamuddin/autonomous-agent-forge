from unittest.mock import patch, MagicMock
from src.swarm.state import SwarmState, Task, CodeState
from src.swarm.llm_util import call_llm

def test_state_creation():
    task = Task(description="Test task", language="python")
    code = CodeState(current="print('hello')")
    state = SwarmState(task=task, code=code, max_iterations=3)
    
    assert state.task.description == "Test task"
    assert state.task.language == "python"
    assert state.code.current == "print('hello')"
    assert state.max_iterations == 3
    assert state.status == "running"
    assert len(state.logs) == 0


def test_call_llm_openrouter_success(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-testkey123")
    monkeypatch.setenv("MOCK_LLM", "false")
    
    messages = [{"role": "user", "content": "Write hello world"}]
    
    mock_res = MagicMock()
    mock_res.raise_for_status = MagicMock()
    mock_res.json.return_value = {
        "choices": [{"message": {"content": "print('hello world')"}}]
    }
    
    with patch("httpx.Client.post", return_value=mock_res) as mock_post:
        result = call_llm("coder", messages)
        assert result == "print('hello world')"
        mock_post.assert_called_once()
        kwargs = mock_post.call_args.kwargs
        assert kwargs["json"]["model"] == "meta-llama/llama-3.3-70b-instruct"
        assert "Authorization" in kwargs["headers"]
        assert kwargs["headers"]["Authorization"] == "Bearer sk-or-v1-testkey123"


def test_call_llm_mock_fallback_when_env_flag_set(monkeypatch):
    monkeypatch.setenv("MOCK_LLM", "true")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-testkey123")
    messages = [{"role": "user", "content": "calculate factorial of n"}]
    
    result = call_llm("coder", messages)
    assert "def calculate_factorial" in result


def test_tester_node_reuses_test_code():
    from src.swarm.tester import tester_node, TesterAgent
    
    task = Task(description="Calculate factorial", language="python")
    code = CodeState(current="def calculate_factorial(n):\n    return 1 if n <= 1 else n * calculate_factorial(n - 1)")
    state = SwarmState(task=task, code=code)
    
    with patch.object(TesterAgent, "generate_tests", return_value="def test_factorial():\n    assert True") as mock_gen:
        with patch.object(TesterAgent, "_run_python_tests") as mock_run:
            mock_run.return_value = MagicMock(passed=True, failures=[])
            
            # First iteration: should generate tests and set state.test_code
            state = tester_node(state)
            assert mock_gen.call_count == 1
            assert state.test_code == "def test_factorial():\n    assert True"
            assert any("Generated initial test suite for this run" in log.detail for log in state.logs)
            
            # Second iteration: should reuse state.test_code without calling generate_tests again
            state.code.current = "def calculate_factorial(n):\n    # updated implementation\n    return 1"
            state = tester_node(state)
            assert mock_gen.call_count == 1  # Still 1, NOT 2!
            assert state.test_code == "def test_factorial():\n    assert True"


