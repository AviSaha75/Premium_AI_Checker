"""
CLI module for Premium AI Checker.
"""
import sys
import json
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from ..core.engine import DetectionEngine
from ..core.models import AnalysisResult, ConfidenceLevel


app = typer.Typer(
    name="premium-ai-checker",
    help="Premium AI Checker - Detect AI-generated text with multi-signal analysis",
    add_completion=False,
)
console = Console()


def get_text_input(
    text: Optional[str] = None,
    file: Optional[str] = None,
    stdin: bool = False,
) -> str:
    """Get text from various input sources."""
    if text is not None:
        return text
    if file is not None:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            console.print(f"[red]Error: File not found: {file}[/red]")
            sys.exit(1)
        except Exception as e:
            console.print(f"[red]Error reading file: {e}[/red]")
            sys.exit(1)
    if stdin or (text is None and file is None):
        # Read from stdin
        if sys.stdin.isatty():
            console.print("[yellow]Reading from stdin... (Ctrl+D to finish)[/yellow]")
        return sys.stdin.read()

    return ""


def format_confidence(confidence: ConfidenceLevel) -> Text:
    """Format confidence level with color."""
    colors = {
        ConfidenceLevel.HIGH: "green",
        ConfidenceLevel.MEDIUM: "yellow",
        ConfidenceLevel.LOW: "orange3",
        ConfidenceLevel.INSUFFICIENT: "red",
    }
    return Text(confidence.value.upper(), style=colors.get(confidence, "white"))


def print_results(result: AnalysisResult, json_output: bool = False):
    """Print analysis results."""
    if json_output:
        # Use sys.stdout.write to avoid any console formatting
        import sys
        sys.stdout.write(json.dumps(result.to_dict(), indent=2) + "\n")
        return

    # Overall score panel
    score_color = "green" if result.overall_score < 30 else "yellow" if result.overall_score < 70 else "red"
    score_text = Text(f"Overall AI Likelihood: {result.overall_score}/100", style=f"bold {score_color}")
    confidence_text = Text(f"Confidence: ", style="bold")
    confidence_text.append(format_confidence(result.confidence))

    panel = Panel(
        f"{score_text}\n{confidence_text}",
        title="Premium AI Checker Results",
        border_style=score_color,
    )
    console.print(panel)

    # Warnings
    if result.warnings:
        console.print("\n[bold yellow]⚠ Warnings:[/bold yellow]")
        for warning in result.warnings:
            console.print(f"  • {warning}")

    # Signal breakdown table
    table = Table(title="Signal Breakdown", show_header=True, header_style="bold cyan")
    table.add_column("Signal", style="bold")
    table.add_column("Score", justify="center")
    table.add_column("Confidence", justify="center")
    table.add_column("Evidence", style="dim")

    for signal in result.signals:
        evidence_str = "; ".join(signal.evidence[:2])  # Show first 2 evidence items
        if len(signal.evidence) > 2:
            evidence_str += f" ... (+{len(signal.evidence) - 2} more)"

        table.add_row(
            signal.name,
            f"{signal.score}/100",
            signal.confidence.value.upper(),
            evidence_str,
        )

    console.print(table)

    # Details for each signal
    console.print("\n[bold]Detailed Analysis:[/bold]")
    for signal in result.signals:
        console.print(f"\n[cyan]{signal.name}[/cyan]")
        for evidence in signal.evidence:
            console.print(f"  • {evidence}")
        if signal.details:
            for key, value in signal.details.items():
                console.print(f"  {key}: {value}")


@app.command()
def check(
    text: Optional[str] = typer.Option(None, "--text", "-t", help="Text to analyze directly"),
    file: Optional[str] = typer.Option(None, "--file", "-f", help="Path to file containing text to analyze"),
    stdin: bool = typer.Option(False, "--stdin", "-s", help="Read text from stdin"),
    json_output: bool = typer.Option(False, "--json", "-j", help="Output results as JSON"),
    with_llm: bool = typer.Option(False, "--with-llm", help="Enable LLM-as-a-judge (requires FREELLM_API_KEY)"),
    llm_model: str = typer.Option("gpt-4o-mini", "--llm-model", help="LLM model to use for judge"),
    min_words: int = typer.Option(200, "--min-words", help="Minimum words for statistical confidence"),
):
    """
    Analyze text for AI-generated content using multi-signal detection.

    Provide text via --text, --file, or --stdin (or pipe to stdin).
    """
    # Get input text
    input_text = get_text_input(text=text, file=file, stdin=stdin)

    if not input_text.strip():
        console.print("[red]Error: No text provided for analysis[/red]")
        sys.exit(1)

    # Run analysis
    engine = DetectionEngine(min_words_for_stats=min_words)
    result = engine.analyze(
        input_text,
        use_llm_judge=with_llm,
        llm_model=llm_model,
    )

    # Output results
    print_results(result, json_output)


@app.command()
def version():
    """Show version information."""
    from .. import __version__
    console.print(f"Premium AI Checker v{__version__}")


if __name__ == "__main__":
    app()