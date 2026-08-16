import click
import json
from rich.console import Console
from rich.syntax import Syntax
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

from src.swarm.graph import run_phase4


@click.command()
@click.argument("task_description")
@click.option("--language", "-l", default="python", type=click.Choice(["python", "javascript"]), help="Programming language")
@click.option("--max-iterations", "-m", default=5, help="Maximum iterations before flagging for human review")
@click.option("--output", "-o", type=click.Path(), help="Output JSON file path")
def cli(task_description: str, language: str, max_iterations: int, output: str):
    """Run the Autonomous DevSecOps Swarm Phase 4: Full loop with Patcher."""
    console = Console()
    
    console.print(f"[bold blue]Starting Phase 4: Coder <-> Tester -> Red-Team -> Patcher (loop)[/bold blue]")
    console.print(f"Task: {task_description}")
    console.print(f"Language: {language}")
    console.print(f"Max Iterations: {max_iterations}")
    console.print()
    
    try:
        final_state = run_phase4(task_description, language, max_iterations)
        
        # Print final state as JSON
        state_json = final_state.model_dump_json(indent=2)
        
        if output:
            with open(output, "w") as f:
                f.write(state_json)
            console.print(f"[green]State saved to {output}[/green]")
        
        console.print("\n[bold]Final State:[/bold]")
        syntax = Syntax(state_json, "json", theme="monokai", line_numbers=True)
        console.print(syntax)
        
        # Print summary
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  Run ID: {final_state.run_id}")
        console.print(f"  Status: {final_state.status}")
        console.print(f"  Iterations: {final_state.iteration}")
        console.print(f"  Tests Passed: {final_state.test.passed if final_state.test else 'N/A'}")
        console.print(f"  Static Findings: {len(final_state.vulnerabilities.static_findings)}")
        console.print(f"  LLM Findings: {len(final_state.vulnerabilities.llm_findings)}")
        console.print(f"  Patches Applied: {len(final_state.patch_history)}")
        console.print(f"  Log Entries: {len(final_state.logs)}")
        
        if final_state.test and not final_state.test.passed:
            console.print(f"  Failures: {final_state.test.failures}")
        
        if final_state.vulnerabilities.static_findings:
            console.print(f"\n[bold]Static Vulnerabilities:[/bold]")
            for finding in final_state.vulnerabilities.static_findings:
                console.print(f"  [{finding.severity.upper()}] {finding.tool}: {finding.description} at {finding.location}")
        
        if final_state.vulnerabilities.llm_findings:
            console.print(f"\n[bold]LLM Vulnerabilities:[/bold]")
            for finding in final_state.vulnerabilities.llm_findings:
                console.print(f"  [{finding.severity.upper()}] {finding.vulnerability_class}: {finding.description} at {finding.location}")
        
        if final_state.patch_history:
            console.print(f"\n[bold]Patch History:[/bold]")
            for patch in final_state.patch_history:
                console.print(f"  - {patch.vulnerability_addressed}: {patch.explanation}")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise click.Abort()


if __name__ == "__main__":
    cli()